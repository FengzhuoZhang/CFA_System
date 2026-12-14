// OCR rendered 2026 exam pages. Each argument is one PNG or JPEG page image.
// Emits one JSON object per image with ordered text lines and source boxes.
import Foundation
import Vision

for file in CommandLine.arguments.dropFirst() {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    // Chinese first is essential: English-first OCR turns the section and
    // answer labels into symbol noise even on otherwise clear pages.
    request.recognitionLanguages = ["zh-Hans", "en-US"]
    request.usesLanguageCorrection = false
    do {
        let handler = VNImageRequestHandler(url: URL(fileURLWithPath: file), options: [:])
        try handler.perform([request])
        let lines: [[String: Any]] = (request.results ?? []).compactMap { observation in
            guard let candidate = observation.topCandidates(1).first else { return nil }
            let box = observation.boundingBox
            return [
                "text": candidate.string,
                "confidence": candidate.confidence,
                "x": box.origin.x,
                "y": box.origin.y,
                "w": box.width,
                "h": box.height,
            ]
        }
        let record: [String: Any] = ["file": file, "lines": lines]
        let encoded = try JSONSerialization.data(withJSONObject: record)
        print(String(data: encoded, encoding: .utf8)!)
        fflush(stdout)
    } catch {
        FileHandle.standardError.write(Data("OCR failed for \(file): \(error)\n".utf8))
        exit(1)
    }
}
