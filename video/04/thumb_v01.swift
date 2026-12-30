// video/04 で swift thumb_v01.swift [新規出力先]。原画と過去の採用版は読み取りのみ。
// 第3話と同じ明朝体を使用。書き出しと文字描画は ../03/thumb_v01.swift に準拠。
import AppKit
import CoreText
import ImageIO

let folder = URL(fileURLWithPath: CommandLine.arguments.dropFirst().first ?? "build/サムネイル試作_v01", isDirectory:true)
try FileManager.default.createDirectory(at:folder,withIntermediateDirectories:true)
let srgb = CGColorSpace(name:CGColorSpace.sRGB)!
func ink(_ n:Int, _ alpha:CGFloat = 1) -> CGColor {
    CGColor(srgbRed:CGFloat(n>>16)/255,green:CGFloat((n>>8)&255)/255,blue:CGFloat(n&255)/255,alpha:alpha)
}
func read(_ path:String) -> CGImage {
    let src = CGImageSourceCreateWithURL(URL(fileURLWithPath:path) as CFURL,nil)!
    return CGImageSourceCreateImageAtIndex(src,0,nil)!
}
func canvas(_ w:Int,_ h:Int) -> CGContext {
    let c = CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:srgb,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    c.interpolationQuality = .high
    c.setFillColor(ink(0x171514)); c.fill(CGRect(x:0,y:0,width:w,height:h))
    return c
}
func save(_ c:CGContext,_ url:URL) throws {
    let data = NSMutableData()
    let jpeg = url.pathExtension == "jpg"
    let dst = CGImageDestinationCreateWithData(data, (jpeg ? "public.jpeg":"public.png") as CFString,1,nil)!
    CGImageDestinationAddImage(dst,c.makeImage()!,[kCGImageDestinationLossyCompressionQuality:0.95] as CFDictionary)
    precondition(CGImageDestinationFinalize(dst))
    try (data as Data).write(to:url,options:.withoutOverwriting)
    print(url.lastPathComponent,c.width,c.height,data.length)
}
let mincho = "HiraMinProN-W6"
func typeLine(_ c:CGContext,_ str:String,_ x:CGFloat,_ top:CGFloat,_ size:CGFloat,
              _ color:Int = 0xffffff,_ edge:CGFloat = 0,_ font:String = mincho) {
    let f = CTFontCreateWithName(font as CFString,size,nil)
    let line = CTLineCreateWithAttributedString(NSAttributedString(string:str,attributes:[
        .font:f, NSAttributedString.Key(kCTForegroundColorFromContextAttributeName as String):true]))
    let b = CTLineGetBoundsWithOptions(line,[.useGlyphPathBounds])
    let p = CGPoint(x:round(x-b.midX),y:round(CGFloat(c.height)-top-b.midY))
    c.saveGState(); c.textMatrix = .identity
    if edge>0 {
        c.setLineJoin(.round); c.setLineWidth(edge*2)
        c.setTextDrawingMode(.fillStroke);c.setFillColor(ink(0x1a0e14)); c.setStrokeColor(ink(0x1a0e14,0.91))
        c.setShadow(offset:CGSize(width:0,height:-3),blur:edge*2.2,color:ink(0x0f0909,0.95))
        c.textPosition = p; CTLineDraw(line,c)
        c.setShadow(offset:.zero,blur:0,color:nil)
    }
    c.setTextDrawingMode(.fill); c.setFillColor(ink(color))
    c.textPosition = p; CTLineDraw(line,c); c.restoreGState()
}
let paper = 0xfffcf3, gold = 0xffdf83
let photo = read("絵/サムネイル試作_v01/パン屋の母娘_文字なし.png")
let page = canvas(1280,720)
page.draw(photo,in:CGRect(x:0,y:0,width:1280,height:720))
typeLine(page,"昭和",118,66,90,0xffffff,5.5)
typeLine(page,"令和",1162,66,90,0xffffff,5.5)
for (s,y,pt) in [("お",114,166),("か",284,148),("え",440,146),("り",595,148)] {
    typeLine(page,s,638,CGFloat(y),CGFloat(pt),s=="お" ? gold:paper,2.5)
}
let file = folder.appendingPathComponent("第4話_おかえりの練習_サムネイル試作_v01.jpg")
try save(page,file)
let photos=[read("../01/build/サムネイル_v09_春には帰る/C改_昭和と令和.jpg"),read("../02/build/サムネイル_v02_中央縦書き/喫茶みずいろ_サムネ_v02_中央縦書き.jpg"),read("../03/build/サムネイル候補_v01/A_電話と終電.jpg"),read(file.path)]
let titles=["二番線の約束","喫茶みずいろ","終電のレモンソーダ","おかえりの練習"]
let times=["5:35","5:32","6:23","7:40"]
let font="HiraginoSans-W5"
func board(_ cols:Int,_ w:Int,_ gap:Int,_ cap:Int,_ filename:String) throws {
    let rows=4/cols, h=w*9/16
    let c=canvas((w+gap)*cols+gap,(h+cap+gap)*rows+gap)
    for i in 0..<4 {
        let x=gap+(w+gap)*(i%cols),top=gap+(h+cap+gap)*(i/cols)
        c.draw(photos[i],in:CGRect(x:x,y:c.height-h-top,width:w,height:h))
        let label="第"+String(i+1)+"話　"+titles[i]+(i==3 ? "　試作":"")
        typeLine(c,label,CGFloat(x+w/2),CGFloat(top+h)+CGFloat(cap)*0.58,CGFloat(cap)*0.45,i==3 ? gold:paper,0,font)
    }
    try save(c,folder.appendingPathComponent(filename))
}
try board(2,768,20,60,"比較_第1話〜第4話_2列.jpg")
try board(4,480,14,44,"比較_第1話〜第4話_横一列.jpg")
let small=canvas(748,215)
for (row,w) in [168,120].enumerated() {
    let h=Int((CGFloat(w)*9/16).rounded())
    for i in 0..<4 {
        let x=14+182*i+(168-w)/2, y=row==0 ? 112:12
        small.draw(photos[i],in:CGRect(x:x,y:y,width:w,height:h))
        let box=CGRect(x:x+w-37,y:y+4,width:33,height:17)
        small.setFillColor(ink(0,0.84));small.addPath(CGPath(roundedRect:box,cornerWidth:3,cornerHeight:3,transform:nil));small.fillPath()
        typeLine(small,times[i],box.midX,CGFloat(small.height)-box.midY,12,0xffffff,0,"HelveticaNeue-Bold")
    }
}
try save(small,folder.appendingPathComponent("縮小比較_168pxと120px_再生時間は仮.png"))
