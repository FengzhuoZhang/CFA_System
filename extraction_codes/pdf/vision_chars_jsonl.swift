// OCR line and character boxes for checking emphasis within embedded PDF images.
// Usage: swift vision_chars_jsonl.swift /tmp/images/*.png > ocr_data/image_chars.jsonl
import Foundation
import Vision

for file in CommandLine.arguments.dropFirst() {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    do {
        let handler = VNImageRequestHandler(url: URL(fileURLWithPath: file), options: [:])
        try handler.perform([request])
        let lines: [[String: Any]] = (request.results ?? []).compactMap { observation in
            guard let candidate = observation.topCandidates(1).first else { return nil }
            let box = observation.boundingBox
            var characters: [[String: Any]] = []
            var index = candidate.string.startIndex
            while index < candidate.string.endIndex {
                let next = candidate.string.index(after: index)
                if let glyph = try? candidate.boundingBox(for: index..<next) {
                    let r = glyph.boundingBox
                    characters.append([
                        "text": String(candidate.string[index..<next]),
                        "x": r.origin.x, "y": r.origin.y,
                        "w": r.width, "h": r.height,
                    ])
                }
                index = next
            }
            return [
                "text": candidate.string, "confidence": candidate.confidence,
                "x": box.origin.x, "y": box.origin.y,
                "w": box.width, "h": box.height,
                "characters": characters,
            ]
        }
        let record: [String: Any] = ["file": file, "lines": lines]
        let encoded = try JSONSerialization.data(withJSONObject: record)
        print(String(data: encoded, encoding: .utf8)!)
    } catch {
        FileHandle.standardError.write(Data("OCR failed for \(file): \(error)\n".utf8))
        exit(1)
    }
}
