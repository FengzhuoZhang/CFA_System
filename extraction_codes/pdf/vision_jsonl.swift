// Recreate the JSON-lines OCR records consumed by generate_pdf_notes_tex.py.
// Usage: swift vision_jsonl.swift /tmp/c4_images/*.png > pdf/ocr_data/c4_ocr.jsonl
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
    } catch {
        FileHandle.standardError.write(Data("OCR failed for \(file): \(error)\n".utf8))
        exit(1)
    }
}
