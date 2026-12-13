// Independent OCR pass for line-by-line proofreading of Pathway screenshots.
// Usage: swift vision_pathway_check.swift /tmp/pw_images/pw_*.png > /tmp/pathway_second_ocr.jsonl
import Foundation
import Vision

for file in CommandLine.arguments.dropFirst() {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = true
    request.recognitionLanguages = ["en-US"]
    do {
        try VNImageRequestHandler(url: URL(fileURLWithPath: file), options: [:]).perform([request])
        let lines: [[String: Any]] = (request.results ?? []).compactMap { observation in
            guard let candidate = observation.topCandidates(1).first else { return nil }
            let box = observation.boundingBox
            return ["text": candidate.string, "confidence": candidate.confidence,
                    "x": box.origin.x, "y": box.origin.y, "w": box.width, "h": box.height]
        }
        let record: [String: Any] = ["file": file, "lines": lines]
        let encoded = try JSONSerialization.data(withJSONObject: record, options: [.sortedKeys])
        print(String(data: encoded, encoding: .utf8)!)
    } catch {
        FileHandle.standardError.write(Data("OCR failed for \(file): \(error)\n".utf8))
        exit(1)
    }
}
