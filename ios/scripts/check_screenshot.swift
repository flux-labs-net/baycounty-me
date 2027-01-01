import CoreGraphics
import Foundation
import ImageIO
import Vision

let path = CommandLine.arguments[1]
let expected = CommandLine.arguments[2]
let awayFromHome = CommandLine.arguments.dropFirst(3).first == "away-from-home"
guard let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil),
      let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
    exit(2)
}

// Ignore the status bar and home indicator. A status-bar-only frame has a
// nearly uniform body, whether the background is light or dark.
let width = 64
let height = 128
guard let sample = CGContext(data: nil, width: width, height: height,
                             bitsPerComponent: 8, bytesPerRow: width * 4,
                             space: CGColorSpaceCreateDeviceRGB(),
                             bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue),
      let pixels = sample.data?.assumingMemoryBound(to: UInt8.self) else {
    exit(2)
}
sample.draw(image, in: CGRect(x: 0, y: 0, width: width, height: height))
var lowest = [255, 255, 255]
var highest = [0, 0, 0]
for row in (height / 8)..<(height * 7 / 8) {
    for column in 0..<width {
        let pixel = (row * width + column) * 4
        for channel in 0..<3 {
            let value = Int(pixels[pixel + channel])
            lowest[channel] = min(lowest[channel], value)
            highest[channel] = max(highest[channel], value)
        }
    }
}
guard zip(highest, lowest).contains(where: { $0.0 - $0.1 > 12 }) else { exit(10) }

if !expected.isEmpty || awayFromHome {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    do {
        // Hosted runners may have no GPU available to Vision.
        for (stage, devices) in try request.supportedComputeStageDevices {
            for case let .cpu(device) in devices {
                request.setComputeDevice(.cpu(device), for: stage)
                break
            }
        }
        try VNImageRequestHandler(cgImage: image).perform([request])
    } catch {
        exit(2)
    }
    let text = (request.results ?? [])
        .compactMap { $0.topCandidates(1).first?.string }
        .joined(separator: " ")
    if awayFromHome && ["Calm view", "Full view", "Everyday answers"].contains(where: text.localizedCaseInsensitiveContains) {
        exit(11)
    }
    if !expected.isEmpty && !text.localizedCaseInsensitiveContains(expected) {
        FileHandle.standardError.write("Screen text: \(text)\n".data(using: .utf8)!)
        exit(11)
    }
}
