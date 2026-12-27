import AppKit

let logo = NSImage(contentsOfFile: CommandLine.arguments[1])!
let iconset = CommandLine.arguments[2]
for points in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let pixels = points * scale
        let bitmap = NSBitmapImageRep(
            bitmapDataPlanes: nil, pixelsWide: pixels, pixelsHigh: pixels, bitsPerSample: 8,
            samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
            bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)
        let canvas = NSRect(x: 0, y: 0, width: pixels, height: pixels)
        let margin = CGFloat(pixels) * 100 / 1024
        logo.draw(in: canvas.insetBy(dx: margin, dy: margin))
        let suffix = scale == 2 ? "@2x" : ""
        let file = URL(fileURLWithPath: "\(iconset)/icon_\(points)x\(points)\(suffix).png")
        try! bitmap.representation(using: .png, properties: [:])!.write(to: file)
    }
}
