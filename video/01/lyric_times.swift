// 曲や声の文字と時刻をMac内蔵の音声認識で書き出す（ja-JP）。swiftc -parse-as-library lyric_times.swift -o build/lyric_times && build/lyric_times 16kHzモノラル.wav
import Foundation
import Speech
import AVFoundation
@main struct M { static func main() async throws {
 let loc=Locale(identifier:"ja-JP")
 print("installed", await SpeechTranscriber.installedLocales.map{$0.identifier})
 print("supported ja", await SpeechTranscriber.supportedLocales.map{$0.identifier}.filter{$0.hasPrefix("ja")})
 guard CommandLine.arguments.count>1 else {return}
 let t=SpeechTranscriber(locale:loc,transcriptionOptions:[],reportingOptions:[],attributeOptions:[.audioTimeRange])
 let a=SpeechAnalyzer(modules:[t]); let f=try AVAudioFile(forReading:URL(fileURLWithPath:CommandLine.arguments[1]))
 let task=Task{ for try await r in t.results { for run in r.text.runs { if let tr=run.audioTimeRange { print(String(format:"%.2f-%.2f",tr.start.seconds,tr.end.seconds),String(r.text[run.range].characters)) } } } }
 if let e=try await a.analyzeSequence(from:f){try await a.finalizeAndFinish(through:e)} else {await a.cancelAndFinishNow()}
 try await task.value } }
