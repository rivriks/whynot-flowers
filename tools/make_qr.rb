#!/usr/bin/env ruby
# Генерация QR-кода для адреса сайта (для отчёта).
# Использование: ruby tools/make_qr.rb "https://ваш-адрес.onrender.com" qr.svg
require 'rqrcode'

url = ARGV[0] || abort('Укажите URL: ruby tools/make_qr.rb <url> [файл.svg]')
out = ARGV[1] || 'qr.svg'

qr = RQRCode::QRCode.new(url, level: :m)
svg = qr.as_svg(
  color: '000000',
  shape_rendering: 'crispEdges',
  module_size: 8,
  standalone: true,
  use_path: true
)
File.write(out, svg)
puts "QR-код сохранён: #{out} (#{url})"
