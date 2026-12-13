import Foundation
import Vision
for file in CommandLine.arguments.dropFirst() {
    let url = URL(fileURLWithPath: file)
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    do {
        let handler = VNImageRequestHandler(url: url, options: [:])
        try handler.perform([request])
        let lines = (request.results ?? []).compactMap { $0.topCandidates(1).first?.string }
        print(url.lastPathComponent + "\t" + lines.joined(separator: " | "))
    } catch { print(url.lastPathComponent + "\tERROR: " + String(describing: error)) }
}
