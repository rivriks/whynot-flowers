#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генератор выгрузки конфигурации 1С «Кафе» (Задание 2).

Запуск:  python3 generate.py                -> dump/          (полная выгрузка)
         python3 generate.py --bez-otchetov -> dump-bez-otchetov/ (без отчётов, для диагностики)
Загрузка: Конфигуратор → Конфигурация → Загрузить конфигурацию из файлов...

Формат сверен со спецификацией: docs/1c-config-objects-spec.md,
docs/1c-configuration-spec.md (github.com/Nikolay-Shirokov/cc-1c-skills).
Все файлы — UTF-8 с BOM. У каждого объекта есть StandardAttributes.
"""
import os
import sys
import uuid as uuidlib

BEZ_OTCHETOV = "--bez-otchetov" in sys.argv
_suffix = "-bez-otchetov" if BEZ_OTCHETOV else ""
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dump" + _suffix)
VERSION = "2.17"

def U():
    return str(uuidlib.uuid4())

NS = ('xmlns="http://v8.1c.ru/8.3/MDClasses"\n'
      '\t\txmlns:app="http://v8.1c.ru/8.2/managed-application/core"\n'
      '\t\txmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config"\n'
      '\t\txmlns:cmi="http://v8.1c.ru/8.2/managed-application/cmi"\n'
      '\t\txmlns:ent="http://v8.1c.ru/8.1/data/enterprise"\n'
      '\t\txmlns:lf="http://v8.1c.ru/8.2/managed-application/logform"\n'
      '\t\txmlns:style="http://v8.1c.ru/8.1/data/ui/style"\n'
      '\t\txmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system"\n'
      '\t\txmlns:v8="http://v8.1c.ru/8.1/data/core"\n'
      '\t\txmlns:v8ui="http://v8.1c.ru/8.1/data/ui"\n'
      '\t\txmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web"\n'
      '\t\txmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows"\n'
      '\t\txmlns:xen="http://v8.1c.ru/8.3/xcf/enums"\n'
      '\t\txmlns:xpr="http://v8.1c.ru/8.3/xcf/predef"\n'
      '\t\txmlns:xr="http://v8.1c.ru/8.3/xcf/readable"\n'
      '\t\txmlns:xs="http://www.w3.org/2001/XMLSchema"\n'
      '\t\txmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"')

def wrap(body):
    return '<?xml version="1.0" encoding="UTF-8"?>\n<MetaDataObject %s version="%s">\n%s\n</MetaDataObject>\n' % (NS, VERSION, body)

def syn(text):
    return ('<Synonym>\n\t\t\t<v8:item>\n\t\t\t\t<v8:lang>ru</v8:lang>\n'
            '\t\t\t\t<v8:content>%s</v8:content>\n\t\t\t</v8:item>\n\t\t</Synonym>' % text)

# --- registry вложенных записей для ConfigDumpInfo ---
NESTED = {}   # "Catalog.Кафе" -> [(name, uuid), ...]
def reg_nested(md_name, sub_name, uuid_):
    NESTED.setdefault(md_name, []).append((sub_name, uuid_))

def t_string(length):
    return ('<Type>\n\t\t\t<v8:Type>xs:string</v8:Type>\n\t\t\t<v8:StringQualifiers>\n'
            '\t\t\t\t<v8:Length>%d</v8:Length>\n\t\t\t\t<v8:AllowedLength>Variable</v8:AllowedLength>\n'
            '\t\t\t</v8:StringQualifiers>\n\t\t</Type>' % length)

def t_decimal(digits, frac):
    return ('<Type>\n\t\t\t<v8:Type>xs:decimal</v8:Type>\n\t\t\t<v8:NumberQualifiers>\n'
            '\t\t\t\t<v8:Digits>%d</v8:Digits>\n\t\t\t\t<v8:FractionDigits>%d</v8:FractionDigits>\n'
            '\t\t\t\t<v8:AllowedSign>Nonnegative</v8:AllowedSign>\n\t\t\t</v8:NumberQualifiers>\n\t\t</Type>'
            % (digits, frac))

def t_ref(refname):
    return '<Type>\n\t\t\t<v8:Type>cfg:%s</v8:Type>\n\t\t</Type>' % refname

def attr_xml(uuid_, md_name, name, syn_text, type_xml, fill_checking="DontCheck", stored=True, in_ts=False):
    """Реквизит (Attribute). md_name — полное имя для ConfigDumpInfo (или None)."""
    p = ['\t<Attribute uuid="%s">' % uuid_,
         '\t\t<Properties>',
         '\t\t\t<Name>%s</Name>' % name,
         '\t\t\t' + syn(syn_text),
         '\t\t\t<Comment/>',
         '\t\t\t' + type_xml,
         '\t\t\t<PasswordMode>false</PasswordMode>',
         '\t\t\t<Format/>',
         '\t\t\t<EditFormat/>',
         '\t\t\t<ToolTip/>',
         '\t\t\t<MarkNegatives>false</MarkNegatives>',
         '\t\t\t<Mask/>',
         '\t\t\t<MultiLine>false</MultiLine>',
         '\t\t\t<ExtendedEdit>false</ExtendedEdit>',
         '\t\t\t<MinValue xsi:nil="true"/>',
         '\t\t\t<MaxValue xsi:nil="true"/>']
    if not in_ts:
        p += ['\t\t\t<FillFromFillingValue>false</FillFromFillingValue>',
              '\t\t\t<FillValue xsi:nil="true"/>']
    p += ['\t\t\t<FillChecking>%s</FillChecking>' % fill_checking]
    p += ['\t\t\t<ChoiceFoldersAndItems>Items</ChoiceFoldersAndItems>',
          '\t\t\t<ChoiceParameterLinks/>',
          '\t\t\t<ChoiceParameters/>',
          '\t\t\t<QuickChoice>Auto</QuickChoice>',
          '\t\t\t<CreateOnInput>Auto</CreateOnInput>',
          '\t\t\t<ChoiceForm/>',
          '\t\t\t<LinkByType/>',
          '\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>']
    if not in_ts:
        p += ['\t\t\t<Indexing>DontIndex</Indexing>',
              '\t\t\t<FullTextSearch>Use</FullTextSearch>',
              '\t\t\t<DataHistory>Use</DataHistory>']
    p += ['\t\t</Properties>', '\t</Attribute>']
    if md_name:
        reg_nested(md_name.split('.')[0] + '.' + md_name.split('.')[1], md_name, uuid_)
    return '\n'.join(p)

def std_attr(name, syn_text, fill_checking="DontCheck"):
    return '\n'.join([
        '\t\t\t<xr:StandardAttribute name="%s">' % name,
        '\t\t\t\t<xr:LinkByType/>',
        '\t\t\t\t<xr:FillChecking>%s</xr:FillChecking>' % fill_checking,
        '\t\t\t\t<xr:MultiLine>false</xr:MultiLine>',
        '\t\t\t\t<xr:FillFromFillingValue>false</xr:FillFromFillingValue>',
        '\t\t\t\t<xr:CreateOnInput>Auto</xr:CreateOnInput>',
        '\t\t\t\t<xr:MaxValue xsi:nil="true"/>',
        '\t\t\t\t<xr:ToolTip/>',
        '\t\t\t\t<xr:ExtendedEdit>false</xr:ExtendedEdit>',
        '\t\t\t\t<xr:Format/>',
        '\t\t\t\t<xr:ChoiceForm/>',
        '\t\t\t\t<xr:QuickChoice>Auto</xr:QuickChoice>',
        '\t\t\t\t<xr:ChoiceHistoryOnInput>Auto</xr:ChoiceHistoryOnInput>',
        '\t\t\t\t<xr:EditFormat/>',
        '\t\t\t\t<xr:PasswordMode>false</xr:PasswordMode>',
        '\t\t\t\t<xr:DataHistory>Use</xr:DataHistory>',
        '\t\t\t\t<xr:MarkNegatives>false</xr:MarkNegatives>',
        '\t\t\t\t<xr:MinValue xsi:nil="true"/>',
        '\t\t\t\t<xr:Synonym>\n\t\t\t\t\t<v8:item>\n\t\t\t\t\t\t<v8:lang>ru</v8:lang>\n'
        '\t\t\t\t\t\t<v8:content>%s</v8:content>\n\t\t\t\t\t</v8:item>\n\t\t\t\t</xr:Synonym>' % syn_text,
        '\t\t\t\t<xr:Comment/>',
        '\t\t\t\t<xr:FullTextSearch>Use</xr:FullTextSearch>',
        '\t\t\t\t<xr:ChoiceParameterLinks/>',
        '\t\t\t\t<xr:FillValue xsi:nil="true"/>',
        '\t\t\t\t<xr:Mask/>',
        '\t\t\t\t<xr:ChoiceParameters/>',
        '\t\t\t</xr:StandardAttribute>'])

def std_attrs_block(items):
    inner = '\n'.join(items)
    return '<StandardAttributes>\n%s\n\t\t</StandardAttributes>' % inner

def gentypes(prefixes, objname):
    out = ['\t<InternalInfo>']
    for tname, cat in prefixes:
        out.append('\t\t<xr:GeneratedType name="%s.%s" category="%s">' % (tname, objname, cat))
        out.append('\t\t\t<xr:TypeId>%s</xr:TypeId>' % U())
        out.append('\t\t\t<xr:ValueId>%s</xr:ValueId>' % U())
        out.append('\t\t</xr:GeneratedType>')
    out.append('\t</InternalInfo>')
    return '\n'.join(out)

CAT_G = [("CatalogObject", "Object"), ("CatalogRef", "Ref"),
         ("CatalogSelection", "Selection"), ("CatalogList", "List"), ("CatalogManager", "Manager")]
DOC_G = [("DocumentObject", "Object"), ("DocumentRef", "Ref"),
         ("DocumentSelection", "Selection"), ("DocumentList", "List"), ("DocumentManager", "Manager")]
REG_G = [("AccumulationRegisterRecord", "Record"), ("AccumulationRegisterManager", "Manager"),
         ("AccumulationRegisterSelection", "Selection"), ("AccumulationRegisterList", "List"),
         ("AccumulationRegisterRecordSet", "RecordSet"), ("AccumulationRegisterRecordKey", "RecordKey")]
REP_G = [("ReportObject", "Object"), ("ReportManager", "Manager")]

def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(content)

# ============================================================
# UUIDs всех объектов
# ============================================================
ID = {}
for k in ["Configuration", "Language", "Кафе", "Меню", "Официанты",
          "ЗаказКлиента", "ПодачаЗаказа", "ОплатаОтКлиента",
          "Продажи", "ЭффективностьПродажОфициантов", "АнализМеню"]:
    ID[k] = U()
CONF_OBJIDS = [U() for _ in range(7)]
A = {}
for n in ["Заказ_НомерЗаказа", "Заказ_Официант", "Заказ_ТЧБлюда",
          "Заказ_ТЧБлюдо", "Заказ_ТЧКоличество",
          "Подача_НомерЗаказа", "Подача_Официант", "Подача_ТЧБлюда",
          "Подача_ТЧБлюдо", "Подача_ТЧКоличество",
          "Оплата_НомерЗаказа", "Оплата_Официант", "Оплата_ОбщаяСтоимость",
          "Оплата_ТЧБлюда", "Оплата_ТЧБлюдо", "Оплата_ТЧКоличество",
          "Оплата_ТЧЦена", "Оплата_ТЧСтоимость",
          "Рег_Сумма", "Рег_Официант", "Рег_Блюдо", "Рег_НомерЗаказа",
          "Шаблон_Эффективность", "Шаблон_Анализ",
          "Команда_Оплата"]:
    A[n] = U()

# ============================================================
# 1. Configuration.xml
# ============================================================
CLASS_IDS = ["9cd510cd-abfc-11d4-9434-004095e12fc7",
             "9fcd25a0-4822-11d4-9414-008048da11f9",
             "e3687481-0a87-462c-a166-9f34594f9bba",
             "9de14907-ec23-4a07-96f0-85521cb6b53b",
             "51f2d5d8-ea4d-4064-8892-82951750031e",
             "e68182ea-4237-4383-967f-90c1e3370bc7",
             "fb282519-d103-4dd3-bc12-cb271d631dfc"]
conf_internal = ['\t<InternalInfo>']
for cid, oid in zip(CLASS_IDS, CONF_OBJIDS):
    conf_internal += ['\t\t<xr:ContainedObject>',
                      '\t\t\t<xr:ClassId>%s</xr:ClassId>' % cid,
                      '\t\t\t<xr:ObjectId>%s</xr:ObjectId>' % oid,
                      '\t\t</xr:ContainedObject>']
conf_internal.append('\t</InternalInfo>')

child_lines = ['\t\t\t<Language>Русский</Language>',
               '\t\t\t<Catalog>Кафе</Catalog>',
               '\t\t\t<Catalog>Меню</Catalog>',
               '\t\t\t<Catalog>Официанты</Catalog>',
               '\t\t\t<Document>ЗаказКлиента</Document>',
               '\t\t\t<Document>ОплатаОтКлиента</Document>',
               '\t\t\t<Document>ПодачаЗаказа</Document>']
if not BEZ_OTCHETOV:
    child_lines += ['\t\t\t<Report>АнализМеню</Report>',
                    '\t\t\t<Report>ЭффективностьПродажОфициантов</Report>']
child_lines.append('\t\t\t<AccumulationRegister>Продажи</AccumulationRegister>')

conf = wrap('\t<Configuration uuid="%s">\n%s\n\t\t<Properties>\n'
            '\t\t\t<Name>Кафе</Name>\n'
            '\t\t\t%s\n'
            '\t\t\t<Comment/>\n'
            '\t\t\t<DefaultRunMode>ManagedApplication</DefaultRunMode>\n'
            '\t\t\t<ScriptVariant>Russian</ScriptVariant>\n'
            '\t\t\t<DefaultLanguage>Language.Русский</DefaultLanguage>\n'
            '\t\t</Properties>\n'
            '\t\t<ChildObjects>\n%s\n\t\t</ChildObjects>\n\t</Configuration>'
            % (ID["Configuration"], '\n'.join(conf_internal), syn("Кафе"), '\n'.join(child_lines)))
write("Configuration.xml", conf)

# ============================================================
# 2. ConfigDumpInfo.xml
# ============================================================
def dump_entry(name, uuid_, nested=True):
    cv = uuidlib.uuid4().hex + "00000000"
    subs = NESTED.get(name) if nested else None
    if subs:
        inner = '\n'.join('\t\t\t<Metadata name="%s.%s" id="%s"/>' % (name, n, i) for n, i in subs)
        return '\t\t<Metadata name="%s" id="%s" configVersion="%s">\n%s\n\t\t</Metadata>' % (name, uuid_, cv, inner)
    return '\t\t<Metadata name="%s" id="%s" configVersion="%s"/>' % (name, uuid_, cv)

entries = [dump_entry("Configuration", ID["Configuration"]),
           dump_entry("Language.Русский", ID["Language"]),
           dump_entry("Catalog.Кафе", ID["Кафе"]),
           dump_entry("Catalog.Меню", ID["Меню"]),
           dump_entry("Catalog.Официанты", ID["Официанты"]),
           dump_entry("Document.ЗаказКлиента", ID["ЗаказКлиента"]),
           dump_entry("Document.ЗаказКлиента.ObjectModule", ID["ЗаказКлиента"] + ".1"),
           dump_entry("Document.ПодачаЗаказа", ID["ПодачаЗаказа"]),
           dump_entry("Document.ПодачаЗаказа.ObjectModule", ID["ПодачаЗаказа"] + ".1"),
           dump_entry("Document.ОплатаОтКлиента", ID["ОплатаОтКлиента"]),
           dump_entry("Document.ОплатаОтКлиента.ObjectModule", ID["ОплатаОтКлиента"] + ".1"),
           dump_entry("Document.ОплатаОтКлиента.ManagerModule", ID["ОплатаОтКлиента"] + ".2"),
           dump_entry("Document.ОплатаОтКлиента.Command.ОплатаПечать", A["Команда_Оплата"])]
if not BEZ_OTCHETOV:
    entries += [dump_entry("Report.ЭффективностьПродажОфициантов", ID["ЭффективностьПродажОфициантов"]),
                dump_entry("Report.ЭффективностьПродажОфициантов.Template.ОсновнаяСхемаКомпоновкиДанных", A["Шаблон_Эффективность"]),
                dump_entry("Report.АнализМеню", ID["АнализМеню"]),
                dump_entry("Report.АнализМеню.Template.ОсновнаяСхемаКомпоновкиДанных", A["Шаблон_Анализ"])]
entries.append(dump_entry("AccumulationRegister.Продажи", ID["Продажи"]))

cfg_dump = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<ConfigDumpInfo xmlns="http://v8.1c.ru/8.3/xcf/dumpinfo"\n'
            '\t\txmlns:xen="http://v8.1c.ru/8.3/xcf/enums"\n'
            '\t\txmlns:xs="http://www.w3.org/2001/XMLSchema"\n'
            '\t\txmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"\n'
            '\t\tformat="Hierarchical" version="%s">\n'
            '\t<ConfigVersions>\n%s\n\t</ConfigVersions>\n</ConfigDumpInfo>\n'
            % (VERSION, '\n'.join(entries)))
write("ConfigDumpInfo.xml", cfg_dump)

# ============================================================
# 3. Язык
# ============================================================
write("Languages/Русский.xml", wrap(
    '\t<Language uuid="%s">\n\t\t<Properties>\n\t\t\t<Name>Русский</Name>\n\t\t\t%s\n\t\t\t<Comment/>\n'
    '\t\t\t<LanguageCode>ru</LanguageCode>\n\t\t</Properties>\n\t</Language>'
    % (ID["Language"], syn("Русский"))))

# ============================================================
# 4. Справочники
# ============================================================
def catalog(name, syn_text, attr_specs):
    """attr_specs: [(uuid_key, имя, синоним, тип, fill_checking)]"""
    md = "Catalog." + name
    attrs = [attr_xml(u, md, n, st, t, fc) for u, n, st, t, fc in attr_specs]
    std = std_attrs_block([
        std_attr("Ref", "Ссылка"),
        std_attr("DeletionMark", "Пометка удаления"),
        std_attr("PredefinedDataName", "Имя предопределённых данных"),
        std_attr("Predefined", "Предопределённый"),
        std_attr("Code", "Код"),
        std_attr("Description", "Наименование"),
    ])
    body = ['\t<Catalog uuid="%s">' % ID[name],
            gentypes(CAT_G, name),
            '\t\t<Properties>',
            '\t\t\t<Name>%s</Name>' % name,
            '\t\t\t' + syn(syn_text),
            '\t\t\t<Comment/>',
            '\t\t\t<UseStandardCommands>true</UseStandardCommands>',
            std,
            '\t\t</Properties>',
            '\t\t<ChildObjects>',
            '\n'.join(attrs),
            '\t\t</ChildObjects>',
            '\t</Catalog>']
    return wrap('\n'.join(body))

write("Catalogs/Кафе.xml", catalog("Кафе", "Кафе", [
    (U(), "ВладелецКафе", "Владелец", t_string(100), "DontCheck"),
    (U(), "Адрес", "Адрес", t_string(200), "DontCheck"),
]))
write("Catalogs/Меню.xml", catalog("Меню", "Меню", [
    (U(), "Масса", "Масса, гр. (мл.)", t_decimal(10, 0), "DontCheck"),
    (U(), "Состав", "Состав", t_string(0), "DontCheck"),
    (U(), "Цена", "Цена", t_decimal(15, 2), "DontCheck"),
]))
write("Catalogs/Официанты.xml", catalog("Официанты", "Официанты", [
    (U(), "Телефон", "Телефон", t_string(20), "DontCheck"),
    (U(), "ГрафикРаботы", "График работы", t_string(100), "DontCheck"),
]))

# ============================================================
# 5. Документы
# ============================================================
def tabular(uuid_, objname, name, syn_text, col_specs, prefix):
    """col_specs: [(uuid_key, имя, синоним, тип, fill_checking)] — реквизиты ТЧ."""
    md = "%s.%s.TabularSection.%s" % (prefix, objname, name)
    internal = ['\t\t<InternalInfo>',
                '\t\t\t<xr:GeneratedType name="%sTabularSection.%s.%s" category="TabularSection">' % (prefix, objname, name),
                '\t\t\t\t<xr:TypeId>%s</xr:TypeId>' % U(),
                '\t\t\t\t<xr:ValueId>%s</xr:ValueId>' % U(),
                '\t\t\t</xr:GeneratedType>',
                '\t\t\t<xr:GeneratedType name="%sTabularSectionRow.%s.%s" category="TabularSectionRow">' % (prefix, objname, name),
                '\t\t\t\t<xr:TypeId>%s</xr:TypeId>' % U(),
                '\t\t\t\t<xr:ValueId>%s</xr:ValueId>' % U(),
                '\t\t\t</xr:GeneratedType>',
                '\t\t</InternalInfo>']
    cols = [attr_xml(u, None, n, st, t, fc, in_ts=True) for u, n, st, t, fc in col_specs]
    # вложенные записи ConfigDumpInfo для колонок ТЧ
    for u, n, st, t, fc in col_specs:
        reg_nested(md, "Attribute." + n, u)
    std = std_attrs_block([std_attr("LineNumber", "Номер строки")])
    body = ['\t<TabularSection uuid="%s">' % uuid_]
    body += internal
    body += ['\t\t<Properties>',
             '\t\t\t<Name>%s</Name>' % name,
             '\t\t\t' + syn(syn_text),
             '\t\t\t<Comment/>',
             '\t\t\t<ToolTip/>',
             '\t\t\t<FillChecking>DontCheck</FillChecking>',
             '\t\t\t' + std,
             '\t\t</Properties>',
             '\t\t<ChildObjects>',
             '\n'.join(cols),
             '\t\t</ChildObjects>',
             '\t</TabularSection>']
    return '\n'.join(body)

def document(name, syn_text, attr_specs, ts_xml, register_records=None, based_on=None):
    md = "Document." + name
    attrs = [attr_xml(u, md, n, st, t, fc) for u, n, st, t, fc in attr_specs]
    body = ['\t<Document uuid="%s">' % ID[name],
            gentypes(DOC_G, name),
            '\t\t<Properties>',
            '\t\t\t<Name>%s</Name>' % name,
            '\t\t\t' + syn(syn_text),
            '\t\t\t<Comment/>',
            '\t\t\t<UseStandardCommands>true</UseStandardCommands>',
            '\t\t\t<NumberType>String</NumberType>',
            '\t\t\t<NumberLength>9</NumberLength>',
            '\t\t\t<NumberAllowedLength>Variable</NumberAllowedLength>',
            '\t\t\t<NumberPeriodicity>Nonperiodical</NumberPeriodicity>',
            '\t\t\t<CheckUnique>true</CheckUnique>',
            '\t\t\t<Autonumbering>true</Autonumbering>',
            '\t\t\t<Posting>Allow</Posting>',
            '\t\t\t<RealTimePosting>Deny</RealTimePosting>',
            '\t\t\t<RegisterRecordsDeletion>AutoDeleteOnUnpost</RegisterRecordsDeletion>',
            '\t\t\t<RegisterRecordsWritingOnPost>WriteSelected</RegisterRecordsWritingOnPost>',
            '\t\t\t<SequenceFilling>AutoFill</SequenceFilling>']
    if register_records:
        body.append('\t\t\t<RegisterRecords>')
        for r in register_records:
            body.append('\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">%s</xr:Item>' % r)
        body.append('\t\t\t</RegisterRecords>')
    else:
        body.append('\t\t\t<RegisterRecords/>')
    if based_on:
        body.append('\t\t\t<BasedOn>')
        for b in based_on:
            body.append('\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">%s</xr:Item>' % b)
        body.append('\t\t\t</BasedOn>')
    else:
        body.append('\t\t\t<BasedOn/>')
    std = std_attrs_block([
        std_attr("Ref", "Ссылка"),
        std_attr("DeletionMark", "Пометка удаления"),
        std_attr("Date", "Дата"),
        std_attr("Number", "Номер"),
        std_attr("Posted", "Проведён"),
    ])
    body += [std, '\t\t</Properties>']
    if attrs or ts_xml:
        body.append('\t\t<ChildObjects>')
        if attrs:
            body.append('\n'.join(attrs))
        if ts_xml:
            body.append(ts_xml)
        body.append('\t\t</ChildObjects>')
    body.append('\t</Document>')
    return wrap('\n'.join(body))

write("Documents/ЗаказКлиента.xml", document(
    "ЗаказКлиента", "Заказ клиента",
    [(A["Заказ_НомерЗаказа"], "НомерЗаказа", "Номер заказа", t_decimal(10, 0), "DontCheck"),
     (A["Заказ_Официант"], "Официант", "Официант", t_ref("CatalogRef.Официанты"), "ShowError")],
    tabular(A["Заказ_ТЧБлюда"], "ЗаказКлиента", "Блюда", "Блюда", [
        (A["Заказ_ТЧБлюдо"], "Блюдо", "Блюдо", t_ref("CatalogRef.Меню"), "ShowError"),
        (A["Заказ_ТЧКоличество"], "Количество", "Количество", t_decimal(10, 0), "DontCheck"),
    ], "Document")))

write("Documents/ПодачаЗаказа.xml", document(
    "ПодачаЗаказа", "Подача заказа",
    [(A["Подача_НомерЗаказа"], "НомерЗаказа", "Номер заказа", t_decimal(10, 0), "DontCheck"),
     (A["Подача_Официант"], "Официант", "Официант", t_ref("CatalogRef.Официанты"), "ShowError")],
    tabular(A["Подача_ТЧБлюда"], "ПодачаЗаказа", "Блюда", "Блюда", [
        (A["Подача_ТЧБлюдо"], "Блюдо", "Блюдо", t_ref("CatalogRef.Меню"), "ShowError"),
        (A["Подача_ТЧКоличество"], "Количество", "Количество", t_decimal(10, 0), "DontCheck"),
    ], "Document"),
    based_on=["Document.ЗаказКлиента"]))

oplata_command = ('<Command uuid="%s">\n\t\t\t<Properties>\n\t\t\t\t<Name>ОплатаПечать</Name>\n'
                  '\t\t\t\t%s\n\t\t\t\t<Comment/>\n\t\t\t\t<Group>FormCommandBarImportant</Group>\n'
                  '\t\t\t\t<CommandParameterType>\n'
                  '\t\t\t\t\t<v8:TypeDescription>\n'
                  '\t\t\t\t\t\t<v8:Type>cfg:DocumentRef.ОплатаОтКлиента</v8:Type>\n'
                  '\t\t\t\t\t</v8:TypeDescription>\n'
                  '\t\t\t\t</CommandParameterType>\n'
                  '\t\t\t\t<ParameterUseMode>Multiple</ParameterUseMode>\n'
                  '\t\t\t\t<ModifiesData>false</ModifiesData>\n'
                  '\t\t\t\t<Representation>Auto</Representation>\n\t\t\t\t<ToolTip/>\n'
                  '\t\t\t\t<Picture/>\n\t\t\t\t<Shortcut/>\n\t\t\t</Properties>\n\t\t</Command>'
                  % (A["Команда_Оплата"], syn("Оплата (печать)")))

oplata_attrs = [attr_xml(A["Оплата_НомерЗаказа"], "Document.ОплатаОтКлиента", "НомерЗаказа", "Номер заказа", t_decimal(10, 0)),
                attr_xml(A["Оплата_Официант"], "Document.ОплатаОтКлиента", "Официант", "Официант", t_ref("CatalogRef.Официанты"), "ShowError"),
                attr_xml(A["Оплата_ОбщаяСтоимость"], "Document.ОплатаОтКлиента", "ОбщаяСтоимостьЗаказа", "Общая стоимость заказа", t_decimal(15, 2))]
oplata_ts = tabular(A["Оплата_ТЧБлюда"], "ОплатаОтКлиента", "Блюда", "Блюда", [
    (A["Оплата_ТЧБлюдо"], "Блюдо", "Блюдо", t_ref("CatalogRef.Меню"), "ShowError"),
    (A["Оплата_ТЧКоличество"], "Количество", "Количество", t_decimal(10, 0), "DontCheck"),
    (A["Оплата_ТЧЦена"], "ЦенаБлюда", "Цена блюда", t_decimal(15, 2), "DontCheck"),
    (A["Оплата_ТЧСтоимость"], "СтоимостьБлюда", "Стоимость блюда", t_decimal(15, 2), "DontCheck"),
], "Document")

body = ['\t<Document uuid="%s">' % ID["ОплатаОтКлиента"],
        gentypes(DOC_G, "ОплатаОтКлиента"),
        '\t\t<Properties>',
        '\t\t\t<Name>ОплатаОтКлиента</Name>',
        '\t\t\t' + syn("Оплата от клиента"),
        '\t\t\t<Comment/>',
        '\t\t\t<UseStandardCommands>true</UseStandardCommands>',
        '\t\t\t<NumberType>String</NumberType>',
        '\t\t\t<NumberLength>9</NumberLength>',
        '\t\t\t<NumberAllowedLength>Variable</NumberAllowedLength>',
        '\t\t\t<NumberPeriodicity>Nonperiodical</NumberPeriodicity>',
        '\t\t\t<CheckUnique>true</CheckUnique>',
        '\t\t\t<Autonumbering>true</Autonumbering>',
        '\t\t\t<Posting>Allow</Posting>',
        '\t\t\t<RealTimePosting>Deny</RealTimePosting>',
        '\t\t\t<RegisterRecordsDeletion>AutoDeleteOnUnpost</RegisterRecordsDeletion>',
        '\t\t\t<RegisterRecordsWritingOnPost>WriteSelected</RegisterRecordsWritingOnPost>',
        '\t\t\t<SequenceFilling>AutoFill</SequenceFilling>',
        '\t\t\t<RegisterRecords>',
        '\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">AccumulationRegister.Продажи</xr:Item>',
        '\t\t\t</RegisterRecords>',
        '\t\t\t<BasedOn>',
        '\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">Document.ПодачаЗаказа</xr:Item>',
        '\t\t\t</BasedOn>',
        std_attrs_block([
            std_attr("Ref", "Ссылка"),
            std_attr("DeletionMark", "Пометка удаления"),
            std_attr("Date", "Дата"),
            std_attr("Number", "Номер"),
            std_attr("Posted", "Проведён"),
        ]),
        '\t\t</Properties>',
        '\t\t<ChildObjects>',
        '\n'.join(oplata_attrs),
        oplata_ts,
        oplata_command,
        '\t\t</ChildObjects>',
        '\t</Document>']
write("Documents/ОплатаОтКлиента.xml", wrap('\n'.join(body)))

# ============================================================
# 6. Регистр накопления Продажи
# ============================================================
def reg_dim(u, name, syn_text, type_xml):
    reg_nested("AccumulationRegister.Продажи", "Dimension." + name, u)
    return '\n'.join([
        '\t<Dimension uuid="%s">' % u,
        '\t\t<Properties>',
        '\t\t\t<Name>%s</Name>' % name,
        '\t\t\t' + syn(syn_text),
        '\t\t\t<Comment/>',
        '\t\t\t' + type_xml,
        '\t\t\t<PasswordMode>false</PasswordMode>',
        '\t\t\t<Format/>',
        '\t\t\t<EditFormat/>',
        '\t\t\t<ToolTip/>',
        '\t\t\t<MarkNegatives>false</MarkNegatives>',
        '\t\t\t<Mask/>',
        '\t\t\t<MultiLine>false</MultiLine>',
        '\t\t\t<ExtendedEdit>false</ExtendedEdit>',
        '\t\t\t<MinValue xsi:nil="true"/>',
        '\t\t\t<MaxValue xsi:nil="true"/>',
        '\t\t\t<FillChecking>DontCheck</FillChecking>',
        '\t\t\t<ChoiceFoldersAndItems>Items</ChoiceFoldersAndItems>',
        '\t\t\t<ChoiceParameterLinks/>',
        '\t\t\t<ChoiceParameters/>',
        '\t\t\t<QuickChoice>Auto</QuickChoice>',
        '\t\t\t<CreateOnInput>Auto</CreateOnInput>',
        '\t\t\t<ChoiceForm/>',
        '\t\t\t<LinkByType/>',
        '\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>',
        '\t\t\t<Indexing>DontIndex</Indexing>',
        '\t\t\t<Master>false</Master>',
        '\t\t\t<MainFilter>true</MainFilter>',
        '\t\t\t<DenyIncompleteValues>false</DenyIncompleteValues>',
        '\t\t</Properties>',
        '\t</Dimension>'])

def reg_res(u, name, syn_text, type_xml):
    reg_nested("AccumulationRegister.Продажи", "Resource." + name, u)
    return '\n'.join([
        '\t<Resource uuid="%s">' % u,
        '\t\t<Properties>',
        '\t\t\t<Name>%s</Name>' % name,
        '\t\t\t' + syn(syn_text),
        '\t\t\t<Comment/>',
        '\t\t\t' + type_xml,
        '\t\t\t<PasswordMode>false</PasswordMode>',
        '\t\t\t<Format/>',
        '\t\t\t<EditFormat/>',
        '\t\t\t<ToolTip/>',
        '\t\t\t<MarkNegatives>false</MarkNegatives>',
        '\t\t\t<Mask/>',
        '\t\t\t<MultiLine>false</MultiLine>',
        '\t\t\t<ExtendedEdit>false</ExtendedEdit>',
        '\t\t\t<MinValue xsi:nil="true"/>',
        '\t\t\t<MaxValue xsi:nil="true"/>',
        '\t\t\t<FillChecking>DontCheck</FillChecking>',
        '\t\t\t<ChoiceParameterLinks/>',
        '\t\t\t<ChoiceParameters/>',
        '\t\t\t<QuickChoice>Auto</QuickChoice>',
        '\t\t\t<CreateOnInput>Auto</CreateOnInput>',
        '\t\t\t<ChoiceForm/>',
        '\t\t\t<LinkByType/>',
        '\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>',
        '\t\t</Properties>',
        '\t</Resource>'])

reg = '\n'.join([
    '\t<AccumulationRegister uuid="%s">' % ID["Продажи"],
    gentypes(REG_G, "Продажи"),
    '\t\t<Properties>',
    '\t\t\t<Name>Продажи</Name>',
    '\t\t\t' + syn("Продажи"),
    '\t\t\t<Comment/>',
    '\t\t\t<UseStandardCommands>true</UseStandardCommands>',
    '\t\t\t<RegisterType>Turnovers</RegisterType>',
    '\t\t\t<EnableTotalsSplitting>false</EnableTotalsSplitting>',
    std_attrs_block([
        std_attr("Active", "Активность"),
        std_attr("Period", "Период"),
        std_attr("Recorder", "Регистратор"),
        std_attr("LineNumber", "Номер строки"),
    ]),
    '\t\t</Properties>',
    '\t\t<ChildObjects>',
    reg_res(A["Рег_Сумма"], "Сумма", "Сумма", t_decimal(15, 2)),
    reg_dim(A["Рег_Официант"], "Официант", "Официант", t_ref("CatalogRef.Официанты")),
    reg_dim(A["Рег_Блюдо"], "Блюдо", "Блюдо", t_ref("CatalogRef.Меню")),
    reg_dim(A["Рег_НомерЗаказа"], "НомерЗаказа", "Номер заказа", t_decimal(10, 0)),
    '\t\t</ChildObjects>',
    '\t</AccumulationRegister>'])
write("AccumulationRegisters/Продажи.xml", wrap(reg))

# ============================================================
# 7. Отчёты СКД
# ============================================================
DCS_NS = ('xmlns="http://v8.1c.ru/8.1/data-composition-system/schema"\n'
          '\t\txmlns:dcscom="http://v8.1c.ru/8.1/data-composition-system/common"\n'
          '\t\txmlns:dcscor="http://v8.1c.ru/8.1/data-composition-system/core"\n'
          '\t\txmlns:dcsset="http://v8.1c.ru/8.1/data-composition-system/settings"\n'
          '\t\txmlns:v8="http://v8.1c.ru/8.1/data/core"\n'
          '\t\txmlns:v8ui="http://v8.1c.ru/8.1/data/ui"\n'
          '\t\txmlns:xs="http://www.w3.org/2001/XMLSchema"\n'
          '\t\txmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"')

def field_item(field, title):
    return ('<dcsset:item xsi:type="dcsset:SelectedItemField">\n'
            '\t\t\t\t\t<dcsset:field>%s</dcsset:field>\n'
            '\t\t\t\t\t<dcsset:lwsTitle>\n'
            '\t\t\t\t\t\t<v8:item>\n\t\t\t\t\t\t\t<v8:lang>ru</v8:lang>\n'
            '\t\t\t\t\t\t\t<v8:content>%s</v8:content>\n\t\t\t\t\t\t</v8:item>\n'
            '\t\t\t\t\t</dcsset:lwsTitle>\n\t\t\t\t</dcsset:item>' % (field, title))

def group_field(field):
    return ('<dcsset:item xsi:type="dcsset:GroupItemField">\n'
            '\t\t\t\t<dcsset:field>%s</dcsset:field>\n'
            '\t\t\t\t<dcsset:groupType>Items</dcsset:groupType>\n'
            '\t\t\t\t<dcsset:periodAdditionType>None</dcsset:periodAdditionType>\n'
            '\t\t\t\t<dcsset:periodAdditionBegin xsi:type="xs:dateTime">0001-01-01T00:00:00</dcsset:periodAdditionBegin>\n'
            '\t\t\t\t<dcsset:periodAdditionEnd xsi:type="xs:dateTime">0001-01-01T00:00:00</dcsset:periodAdditionEnd>\n'
            '\t\t\t</dcsset:item>' % field)

def report(report_name, syn_text, query, selections, totals, structure_items, filter_xml=None):
    template_uuid = A["Шаблон_" + ("Эффективность" if "Эффективность" in report_name else "Анализ")]
    total_xml = '\n'.join(
        '\t\t<totalField>\n\t\t\t<dataPath>%s</dataPath>\n\t\t\t<expression>Сумма(%s)</expression>\n\t\t</totalField>'
        % (t, t) for t in totals)
    selection_xml = '\n'.join(field_item(f, t) for f, t in selections)

    body = ['\t<Report uuid="%s">' % ID[report_name],
            gentypes(REP_G, report_name),
            '\t\t<Properties>',
            '\t\t\t<Name>%s</Name>' % report_name,
            '\t\t\t' + syn(syn_text),
            '\t\t\t<Comment/>',
            '\t\t\t<UseStandardCommands>true</UseStandardCommands>',
            '\t\t\t<MainDataCompositionSchema>Report.%s.Template.ОсновнаяСхемаКомпоновкиДанных</MainDataCompositionSchema>' % report_name,
            '\t\t</Properties>',
            '\t\t<ChildObjects>',
            '\t\t\t<Template uuid="%s">\n\t\t\t\t<Properties>\n\t\t\t\t\t<Name>ОсновнаяСхемаКомпоновкиДанных</Name>\n'
            '\t\t\t\t\t%s\n\t\t\t\t\t<Comment/>\n\t\t\t\t\t<TemplateType>DataCompositionSchema</TemplateType>\n'
            '\t\t\t\t</Properties>\n\t\t\t</Template>' % (template_uuid, syn("Основная схема компоновки данных")),
            '\t\t</ChildObjects>',
            '\t</Report>']
    write("Reports/%s.xml" % report_name, wrap('\n'.join(body)))

    write("Reports/%s/Templates/ОсновнаяСхемаКомпоновкиДанных.xml" % report_name, wrap(
        '\t<Template uuid="%s">\n\t\t<Properties>\n\t\t\t<Name>ОсновнаяСхемаКомпоновкиДанных</Name>\n'
        '\t\t\t%s\n\t\t\t<Comment/>\n\t\t\t<TemplateType>DataCompositionSchema</TemplateType>\n'
        '\t\t</Properties>\n\t</Template>' % (template_uuid, syn("Основная схема компоновки данных"))))

    head = ('<?xml version="1.0" encoding="UTF-8"?>\n<DataCompositionSchema ' + DCS_NS + '>\n'
            '\t<dataSource>\n\t\t<name>ИсточникДанных1</name>\n\t\t<dataSourceType>Local</dataSourceType>\n\t</dataSource>\n'
            '\t<dataSet xsi:type="DataSetQuery">\n'
            '\t\t<name>НаборДанных1</name>\n'
            '\t\t<dataSource>ИсточникДанных1</dataSource>\n'
            '\t\t<query>' + query + '</query>\n'
            '\t</dataSet>\n')
    if total_xml:
        head = head + total_xml + '\n'
    head = head + ('\t<settingsVariant>\n'
                   '\t\t<dcsset:name>Основной</dcsset:name>\n'
                   '\t\t<dcsset:presentation xsi:type="v8:LocalStringType">\n'
                   '\t\t\t<v8:item>\n\t\t\t\t<v8:lang>ru</v8:lang>\n\t\t\t\t<v8:content>Основной</v8:content>\n\t\t\t</v8:item>\n'
                   '\t\t</dcsset:presentation>\n'
                   '\t\t<dcsset:settings xmlns:style="http://v8.1c.ru/8.1/data/ui/style"\n'
                   '\t\t\t\txmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system"\n'
                   '\t\t\t\txmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web"\n'
                   '\t\t\t\txmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows">\n'
                   '\t\t\t<dcsset:selection>\n' + selection_xml + '\n\t\t\t</dcsset:selection>\n')
    if filter_xml:
        head = head + ('\t\t\t<dcsset:filter>\n' + filter_xml + '\n\t\t\t</dcsset:filter>\n')
    head = head + ('\t\t\t<dcsset:order>\n\t\t\t\t<dcsset:item xsi:type="dcsset:OrderItemAuto"/>\n\t\t\t</dcsset:order>\n'
                   '\t\t\t<dcsset:outputParameters>\n'
                   '\t\t\t\t<dcscor:item xsi:type="dcsset:SettingsParameterValue">\n'
                   '\t\t\t\t\t<dcscor:parameter>Заголовок</dcscor:parameter>\n'
                   '\t\t\t\t\t<dcscor:value xsi:type="v8:LocalStringType">\n'
                   '\t\t\t\t\t\t<v8:item>\n\t\t\t\t\t\t\t<v8:lang>ru</v8:lang>\n'
                   '\t\t\t\t\t\t\t<v8:content>' + syn_text + '</v8:content>\n\t\t\t\t\t\t</v8:item>\n'
                   '\t\t\t\t\t</dcscor:value>\n'
                   '\t\t\t\t</dcscor:item>\n'
                   '\t\t\t</dcsset:outputParameters>\n')
    dcs = head + structure_items + '\n\t\t</dcsset:settings>\n\t</settingsVariant>\n</DataCompositionSchema>\n'
    write("Reports/%s/Templates/ОсновнаяСхемаКомпоновкиДанных/Ext/Template.xml" % report_name, dcs)

official_filter = (
    '\t\t\t<dcsset:item xsi:type="dcsset:FilterItemComparison">\n'
    '\t\t\t\t<dcsset:use>false</dcsset:use>\n'
    '\t\t\t\t<dcsset:left xsi:type="dcscor:Field">Официант</dcsset:left>\n'
    '\t\t\t\t<dcsset:comparisonType>Equal</dcsset:comparisonType>\n'
    '\t\t\t\t<dcsset:viewMode>QuickAccess</dcsset:viewMode>\n'
    '\t\t\t\t<dcsset:userSettingID>%s</dcsset:userSettingID>\n'
    '\t\t\t</dcsset:item>' % U())

eff_structure = (
    '\t\t\t<dcsset:item xsi:type="dcsset:StructureItemGroup">\n'
    '\t\t\t\t<dcsset:order>\n\t\t\t\t\t<dcsset:item xsi:type="dcsset:OrderItemAuto"/>\n\t\t\t\t</dcsset:order>\n'
    '\t\t\t\t<dcsset:selection>\n\t\t\t\t\t<dcsset:item xsi:type="dcsset:SelectedItemAuto"/>\n\t\t\t\t</dcsset:selection>\n'
    '\t\t\t</dcsset:item>')

an_structure = (
    '\t\t\t<dcsset:item xsi:type="dcsset:StructureItemGroup">\n'
    '\t\t\t\t<dcsset:groupItems>\n%s\n\t\t\t\t</dcsset:groupItems>\n'
    '\t\t\t\t<dcsset:order>\n'
    '\t\t\t\t\t<dcsset:item xsi:type="dcsset:OrderItemField">\n'
    '\t\t\t\t\t\t<dcsset:field>СуммаОборот</dcsset:field>\n'
    '\t\t\t\t\t\t<dcsset:orderType>Desc</dcsset:orderType>\n'
    '\t\t\t\t\t</dcsset:item>\n'
    '\t\t\t\t</dcsset:order>\n'
    '\t\t\t\t<dcsset:selection>\n'
    '%s\n'
    '\t\t\t\t\t<dcsset:item xsi:type="dcsset:SelectedItemAuto"/>\n'
    '\t\t\t\t</dcsset:selection>\n'
    '\t\t\t</dcsset:item>'
    % ('\n\t\t\t\t\t'.join(group_field("Блюдо").split('\n')),
       '\n'.join('\t\t\t\t\t' + line for line in field_item("СуммаОборот", "Сумма (выручка)").split('\n'))))

if not BEZ_OTCHETOV:
    report("ЭффективностьПродажОфициантов", "Эффективность продаж официантов",
           "ВЫБРАТЬ\n"
           "\tПродажиОбороты.Официант,\n"
           "\tПродажиОбороты.НомерЗаказа,\n"
           "\tПродажиОбороты.СуммаОборот\n"
           "ИЗ\n"
           "\tРегистрНакопления.Продажи.Обороты КАК ПродажиОбороты",
           [("Официант", "Официант"), ("НомерЗаказа", "Номер заказа"), ("СуммаОборот", "Стоимость заказа")],
           ["СуммаОборот"],
           eff_structure, official_filter)

    report("АнализМеню", "Анализ меню",
           "ВЫБРАТЬ\n"
           "\tПродажиОбороты.Блюдо,\n"
           "\tПродажиОбороты.СуммаОборот\n"
           "ИЗ\n"
           "\tРегистрНакопления.Продажи.Обороты КАК ПродажиОбороты",
           [("Блюдо", "Блюдо"), ("СуммаОборот", "Сумма (выручка)")],
           ["СуммаОборот"],
           an_structure, None)

# ============================================================
# 8. Модули (UTF-8 с BOM)
# ============================================================
podacha_module = """Процедура ОбработкаЗаполнения(ДанныеЗаполнения, ТекстЗаполнения, СтандартнаяОбработка)

	Если ТипЗнч(ДанныеЗаполнения) = Тип("ДокументСсылка.ЗаказКлиента") Тогда
		// Заполнение шапки
		НомерЗаказа = ДанныеЗаполнения.НомерЗаказа;
		Официант    = ДанныеЗаполнения.Официант;
		// Заполнение табличной части
		Для Каждого ТекСтрокаБлюда Из ДанныеЗаполнения.Блюда Цикл
			НоваяСтрока = Блюда.Добавить();
			НоваяСтрока.Блюдо      = ТекСтрокаБлюда.Блюдо;
			НоваяСтрока.Количество = ТекСтрокаБлюда.Количество;
		КонецЦикла;
	КонецЕсли;

КонецПроцедуры
"""
write("Documents/ПодачаЗаказа/Ext/ObjectModule.bsl", podacha_module)

oplata_module = """Процедура ОбработкаЗаполнения(ДанныеЗаполнения, ТекстЗаполнения, СтандартнаяОбработка)

	Если ТипЗнч(ДанныеЗаполнения) = Тип("ДокументСсылка.ПодачаЗаказа") Тогда
		// Заполнение шапки
		НомерЗаказа = ДанныеЗаполнения.НомерЗаказа;
		Официант    = ДанныеЗаполнения.Официант;
		// Заполнение табличной части
		Для Каждого ТекСтрокаБлюда Из ДанныеЗаполнения.Блюда Цикл
			НоваяСтрока = Блюда.Добавить();
			НоваяСтрока.Блюдо      = ТекСтрокаБлюда.Блюдо;
			НоваяСтрока.Количество = ТекСтрокаБлюда.Количество;
		КонецЦикла;
	КонецЕсли;

	// Автоматический расчёт цены и стоимости
	Для Каждого СтрокаБлюда Из Блюда Цикл
		СтрокаБлюда.ЦенаБлюда      = СтрокаБлюда.Блюдо.Цена;
		СтрокаБлюда.СтоимостьБлюда = СтрокаБлюда.ЦенаБлюда * СтрокаБлюда.Количество;
	КонецЦикла;

	ОбщаяСтоимостьЗаказа = Блюда.Итог("СтоимостьБлюда");

КонецПроцедуры

Процедура ОбработкаПроведения(Отказ, Режим)

	Движения.Продажи.Записывать = Истина;
	Для Каждого СтрокаБлюда Из Блюда Цикл
		Движение = Движения.Продажи.Добавить();
		Движение.Период      = Дата;
		Движение.Официант    = Официант;
		Движение.НомерЗаказа = НомерЗаказа;
		Движение.Блюдо       = СтрокаБлюда.Блюдо;
		Движение.Сумма       = СтрокаБлюда.СтоимостьБлюда;
	КонецЦикла;

КонецПроцедуры
"""
write("Documents/ОплатаОтКлиента/Ext/ObjectModule.bsl", oplata_module)

oplata_manager = """Процедура Печать(ТабДок, Ссылка) Экспорт

	ТабДок.Очистить();
	ТабДок.Область(1, 1, 1, 4).Текст = "ОПЛАТА";
	ТабДок.Область(2, 1, 2, 4).Текст = "Заказ № " + Формат(Ссылка.НомерЗаказа, "ЧГ=")
		+ " от " + Формат(Ссылка.Дата, "ДЛФ=Д");
	ТабДок.Область(3, 1, 3, 4).Текст = "Официант: " + Строка(Ссылка.Официант);

	ТабДок.Область(5, 1, 5, 1).Текст = "Блюдо";
	ТабДок.Область(5, 2, 5, 2).Текст = "Кол-во";
	ТабДок.Область(5, 3, 5, 3).Текст = "Цена";
	ТабДок.Область(5, 4, 5, 4).Текст = "Стоимость";

	НомерСтроки = 5;
	Для Каждого СтрокаБлюда Из Ссылка.Блюда Цикл
		НомерСтроки = НомерСтроки + 1;
		ТабДок.Область(НомерСтроки, 1, НомерСтроки, 1).Текст = Строка(СтрокаБлюда.Блюдо);
		ТабДок.Область(НомерСтроки, 2, НомерСтроки, 2).Текст = Формат(СтрокаБлюда.Количество, "ЧГ=");
		ТабДок.Область(НомерСтроки, 3, НомерСтроки, 3).Текст = Формат(СтрокаБлюда.ЦенаБлюда, "ЧДЦ=2");
		ТабДок.Область(НомерСтроки, 4, НомерСтроки, 4).Текст = Формат(СтрокаБлюда.СтоимостьБлюда, "ЧДЦ=2");
	КонецЦикла;

	НомерСтроки = НомерСтроки + 2;
	ТабДок.Область(НомерСтроки, 1, НомерСтроки, 4).Текст = "ИТОГО: "
		+ Формат(Ссылка.ОбщаяСтоимостьЗаказа, "ЧДЦ=2");

КонецПроцедуры
"""
write("Documents/ОплатаОтКлиента/Ext/ManagerModule.bsl", oplata_manager)

oplata_command_module = """&НаКлиенте
Процедура ОбработкаКоманды(ПараметрКоманды, ПараметрыВыполненияКоманды)
	ТабДок = ПечатьНаСервере(ПараметрКоманды);
	ТабДок.Показать("Оплата");
КонецПроцедуры

&НаСервере
Функция ПечатьНаСервере(Ссылка)
	ТабДок = Новый ТабличныйДокумент;
	Документы.ОплатаОтКлиента.Печать(ТабДок, Ссылка);
	Возврат ТабДок;
КонецФункции
"""
write("Documents/ОплатаОтКлиента/Commands/ОплатаПечать/Ext/CommandModule.bsl", oplata_command_module)

print("\nГотово. Выгрузка: %s%s" % (ROOT, " (без отчётов)" if BEZ_OTCHETOV else ""))
