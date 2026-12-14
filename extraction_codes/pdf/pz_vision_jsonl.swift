// OCR scanned PZ exam page images with text positions for editable LaTeX.
// Usage: swift pz_vision_jsonl.swift page-0001.jpg page-0002.jpg ...
import Foundation
import Vision

for file in CommandLine.arguments.dropFirst() {
    do {
        try autoreleasepool {
            let request = VNRecognizeTextRequest()
            request.recognitionLevel = .accurate
            request.usesLanguageCorrection = true
            request.automaticallyDetectsLanguage = true
            request.recognitionLanguages = ProcessInfo.processInfo.environment["PZ_OCR_CHINESE_FIRST"] == "1"
                ? ["zh-Hans", "en-US"] : ["en-US", "zh-Hans"]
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
        }
    } catch {
        FileHandle.standardError.write(Data("OCR failed for \(file): \(error)\n".utf8))
        exit(1)
    }
}
