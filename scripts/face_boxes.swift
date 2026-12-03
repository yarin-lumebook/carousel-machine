// Face boxes and the child's head top in pictures, with Apple's Vision framework on this Mac (no network, no paid tool).
// Yarin, 03 Dec 2026: "Never let graphics hide the kid's face on the first slide", then "Never let text or graphics hide
// the kid's head". compose_slides.py reads this to keep the cover's text block above the top of the child's head.
//
//   swift face_boxes.swift IMAGE [IMAGE ...]
//
// Prints one JSON object: {"IMAGE": {"faces": [{"x","y","w","h"}...], "head_top": y or null}} with fractions of the
// picture's width and height, y measured from the TOP. The child is the biggest face; head_top is the highest pixel of
// the person outline (Vision person segmentation, accurate) in the columns of the middle half of that face, so hair,
// a hat or raised hands right above the head count as head.
import Foundation
import Vision
import AppKit
import CoreVideo

func headTop(_ cg: CGImage, face: CGRect) -> Double? {
    let req = VNGeneratePersonSegmentationRequest()
    req.qualityLevel = .accurate
    req.outputPixelFormat = kCVPixelFormatType_OneComponent8
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    guard (try? handler.perform([req])) != nil, let buf = req.results?.first?.pixelBuffer else { return nil }
    CVPixelBufferLockBaseAddress(buf, .readOnly)
    defer { CVPixelBufferUnlockBaseAddress(buf, .readOnly) }
    let w = CVPixelBufferGetWidth(buf), h = CVPixelBufferGetHeight(buf), row = CVPixelBufferGetBytesPerRow(buf)
    guard let base = CVPixelBufferGetBaseAddress(buf)?.assumingMemoryBound(to: UInt8.self) else { return nil }
    // face in mask pixels (Vision boxes have y from the bottom)
    let x0 = Int((face.minX + face.width * 0.25) * Double(w)), x1 = Int((face.maxX - face.width * 0.25) * Double(w))
    let faceTop = Int((1 - face.maxY) * Double(h))
    var top = faceTop
    // walk up from the face top while the outline continues in those columns
    var y = faceTop
    while y >= 0 {
        var hits = 0
        for x in max(0, x0)..<min(w, max(x0 + 1, x1)) where base[y * row + x] > 127 { hits += 1 }
        if hits * 10 < max(1, x1 - x0) { break }   // under a tenth of the columns: the head ended
        top = y; y -= 1
    }
    return Double(top) / Double(h)
}

var out: [String: [String: Any]] = [:]
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { out[path] = ["faces": [], "head_top": NSNull()]; continue }
    let req = VNDetectFaceRectanglesRequest()
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    let faces = req.results ?? []
    let boxes = faces.map { f -> [String: Double] in
        let b = f.boundingBox
        return ["x": Double(b.minX), "y": Double(1 - b.maxY), "w": Double(b.width), "h": Double(b.height)]
    }
    var head: Any = NSNull()
    if let kid = faces.max(by: { $0.boundingBox.width * $0.boundingBox.height < $1.boundingBox.width * $1.boundingBox.height }),
       let t = headTop(cg, face: kid.boundingBox) { head = t }
    out[path] = ["faces": boxes, "head_top": head]
}
let data = try! JSONSerialization.data(withJSONObject: out, options: [.sortedKeys])
print(String(data: data, encoding: .utf8)!)
