// cd video/02 && swift thumb_v02.swift [新規出力フォルダ]
// v01と同じ2枚の原画、配置と明るさ。第1話C改を基準に中央に縦組みする。
import AppKit
import CoreText
import ImageIO

let folder = URL(fileURLWithPath: CommandLine.arguments.dropFirst().first ?? "build/サムネイル_v02_中央縦書き", isDirectory:true)
try FileManager.default.createDirectory(at:folder,withIntermediateDirectories:true)
let cover = folder.appendingPathComponent("喫茶みずいろ_サムネ_v02_中央縦書き.jpg")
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
let art = canvas(1280,720)
func portrait(_ path:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ at:CGFloat) {
    let pic = read(path), scale = 1280/w
    let h = round(CGFloat(pic.height)*scale)
    art.draw(pic,in:CGRect(x:round(at-x*scale), y:720+round(y*scale)-h,width:round(CGFloat(pic.width)*scale),height:h))
}
portrait("絵/b02_toru.png",505,8,1010,330)
art.saveGState()
art.move(to:CGPoint(x:670,y:720)); art.addLine(to:CGPoint(x:1280,y:720))
art.addLine(to:CGPoint(x:1280,y:0)); art.addLine(to:CGPoint(x:610,y:0)); art.closePath();art.clip()
portrait("絵/c05_mado.png",425,75,800,965)
art.restoreGState()
// 元の明度倍率・足元の陰影を保持。中央だけ滑らかに落とし、仕切りの白線は引かない。
let px = art.data!.assumingMemoryBound(to:UInt8.self)
let mid = (0..<1280).map { 0.79*exp(-pow((Double($0)-640)/119,2)) }
for y in 0..<720 {
    let bottom = max(0,Double(y)/719-120/255.0)
    for x in 0..<1280 {
        let i = 4*(y*1280+x), a = mid[x]
        for (k,col) in [16.0,10.0,14.0].enumerated() {
            let base = min(255,Double(px[i+k])*1.32)
            px[i+k] = UInt8((base*(1-bottom)+bottom*col)*(1-a)+a*col)
        }
    }
}
typeLine(art,"昭和",120,66,92,0xffffff,8)
typeLine(art,"令和",1160,66,92,0xffffff,8)
typeLine(art,"言",640,113,180,0xffce88,4)
for (n,g) in "わないで".enumerated() {
    typeLine(art,String(g),640,CGFloat(262+118*n),118,0xfffdf9,4)
}
try save(art,cover)

let images = [read("../01/build/サムネイル_v09_春には帰る/C改_昭和と令和.jpg"),read("build/喫茶みずいろ_サムネ.jpg"),read(cover.path)]
let labels = ["第1話　春には帰る","第2話　横書き（予約中）","第2話　中央縦書き（新案）"]
for small in [false,true] {
    let w = small ? 160:544, h = w*9/16, gap = small ? 8:16, head = small ? 0:56
    let sheet = canvas(w*3+gap*4,h+head+gap*2)
    for i in 0..<3 {
        let x = gap+i*(w+gap)
        sheet.draw(images[i],in:CGRect(x:x,y:gap,width:w,height:h))
        if small {
            let box = CGRect(x:x+w-47,y:gap+4,width:43,height:21)
            sheet.setFillColor(ink(0x000000,0.82))
            sheet.addPath(CGPath(roundedRect:box,cornerWidth:4,cornerHeight:4,transform:nil)); sheet.fillPath()
            typeLine(sheet,i==0 ? "5:35":"5:32",box.midX,CGFloat(sheet.height)-box.midY,14,0xffffff,0,"HelveticaNeue-Bold")
        } else {
            typeLine(sheet,labels[i],CGFloat(x+w/2),37,24,i==2 ? 0xffce88:0xfffdf9,0,"HiraginoSans-W5")
        }
    }
    try save(sheet,folder.appendingPathComponent(small ? "縮小比較_再生時間あり.png":"比較_第1話_横書き_中央縦書き.jpg"))
}
