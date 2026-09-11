// Render tiap halaman PDF ke PNG (pratinjau) dan cetak halaman yang memuat caption Tabel/Gambar.
// swift skripsi/tools/render_pdf.swift <in.pdf> <out_dir>
import Foundation
import PDFKit
import AppKit
let args = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: args[1]))!
let out = args[2]; let scale: CGFloat = 1.3
let re = try! NSRegularExpression(pattern: "(Gambar|Tabel) \\d+\\.\\d+:")
for i in 0..<doc.pageCount {
    let page = doc.page(at: i)!
    let b = page.bounds(for: .mediaBox)
    let img = NSImage(size: NSSize(width: b.width*scale, height: b.height*scale))
    img.lockFocus()
    NSColor.white.setFill(); NSRect(origin: .zero, size: img.size).fill()
    let ctx = NSGraphicsContext.current!.cgContext
    ctx.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: ctx)
    img.unlockFocus()
    let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/p\(String(format: "%02d", i+1)).png"))
    let t = page.string ?? ""
    let ms = re.matches(in: t, range: NSRange(t.startIndex..., in: t)).map { String(t[Range($0.range, in: t)!]) }
    if !ms.isEmpty && i > 16 { print("p\(i+1): \(ms.joined(separator: ", "))") }
}
print("pages", doc.pageCount)
