// Lifts the one object out of a made sticker picture onto a transparent background, with Apple's Vision framework on
// this Mac (the same "lift subject" the Photos app uses; no network, no paid tool). sticker_list.py calls it after the
// OpenAI Images API made the sticker on a plain light background.
//
//   swift lift_sticker.swift IN.png OUT.png
//
// Exit 0 and OUT written when an object was found, exit 2 when Vision found none (sticker_list.py then keys out the
// plain background itself).
import Foundation
import Vision
import AppKit
import CoreImage

let args = CommandLine.arguments
guard args.count == 3, let src = NSImage(contentsOfFile: args[1]),
      let cg = src.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    FileHandle.standardError.write("usage: swift lift_sticker.swift IN.png OUT.png\n".data(using: .utf8)!)
    exit(1)
}
let req = VNGenerateForegroundInstanceMaskRequest()
let handler = VNImageRequestHandler(cgImage: cg, options: [:])
do { try handler.perform([req]) } catch { exit(2) }
guard let result = req.results?.first, !result.allInstances.isEmpty,
      let buf = try? result.generateMaskedImage(ofInstances: result.allInstances, from: handler, croppedToInstancesExtent: true) else { exit(2) }
let ci = CIImage(cvPixelBuffer: buf)
let ctx = CIContext()
guard let space = CGColorSpace(name: CGColorSpace.sRGB),
      let png = ctx.pngRepresentation(of: ci, format: .RGBA8, colorSpace: space) else { exit(2) }
do { try png.write(to: URL(fileURLWithPath: args[2])) } catch { exit(1) }
exit(0)
