import Foundation
let data = FileHandle.standardInput.readDataToEndOfFile()
let arr = try! JSONSerialization.jsonObject(with: data) as! [String]
let out = arr.map { $0.applyingTransform(StringTransform("Hans-Hant"), reverse: false) ?? $0 }
FileHandle.standardOutput.write(try! JSONSerialization.data(withJSONObject: out))
