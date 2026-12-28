// cd video/03 && swift thumb_v01.swift [新規出力フォルダ]
// 第3話サムネイル候補3案。文字の書体・大きさ・縁取り・中央の落とし方は第2話 thumb_v02.swift と同じ。
import AppKit
import CoreText
import ImageIO

let folder = URL(fileURLWithPath: CommandLine.arguments.dropFirst().first ?? "build/サムネイル候補_v01", isDirectory:true)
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
// 元絵, 元絵の横位置, 縦位置, 画面幅に入れる元絵の画素数, 画面上の横位置, 明るさ
typealias Side = (path:String,x:CGFloat,y:CGFloat,w:CGFloat,at:CGFloat,gain:Double)
let lemon = 0xffe45c      // 頭の一字の差し色。第1話は桜色、第2話は琥珀色、第3話はレモン色
func make(_ name:String,_ l:Side,_ r:Side,_ words:String) throws -> CGImage {
    let art = canvas(1280,720)
    func portrait(_ s:Side) {
        let pic = read(s.path), scale = 1280/s.w, h = round(CGFloat(pic.height)*scale)
        art.draw(pic,in:CGRect(x:round(s.at-s.x*scale),y:720+round(s.y*scale)-h,width:round(CGFloat(pic.width)*scale),height:h))
    }
    portrait(l)
    art.saveGState()
    art.move(to:CGPoint(x:670,y:720)); art.addLine(to:CGPoint(x:1280,y:720))
    art.addLine(to:CGPoint(x:1280,y:0)); art.addLine(to:CGPoint(x:610,y:0)); art.closePath(); art.clip()
    portrait(r); art.restoreGState()
    let px = art.data!.assumingMemoryBound(to:UInt8.self)
    let mid = (0..<1280).map { 0.79*exp(-pow((Double($0)-640)/119,2)) }
    for y in 0..<720 {
        let bottom = max(0,Double(y)/719-120/255.0)*0.8
        for x in 0..<1280 {
            let i = 4*(y*1280+x), a = mid[x], g = x<640 ? l.gain:r.gain
            let lit = (0..<3).map { k -> Double in let v=1-pow(1-Double(px[i+k])/255,g); return v+0.55*v*(1-v)*(v-0.42)*2 }      // 白とびを抑えて明るくし、暗部は締める
            let lum = 0.3*lit[0]+0.59*lit[1]+0.11*lit[2]
            for (k,col) in [16.0,10.0,14.0].enumerated() {
                let base = 255*min(1,max(0,lum+(lit[k]-lum)*1.28+[0.012,0,-0.012][k]))      // 過去2話の暖かい肌色に寄せる
                px[i+k] = UInt8((base*(1-bottom)+bottom*col)*(1-a)+a*col)
            }
        }
    }
    typeLine(art,"昭和",120,66,92,0xffffff,8); typeLine(art,"令和",1160,66,92,0xffffff,8)
    let g = words.map(String.init), n = g.count
    if n==3 { for (i,c) in g.enumerated() { typeLine(art,c,640,CGFloat(150+205*i),i==0 ? 200:190,i==0 ? lemon:0xfffdf9,4) } }
    else {
        typeLine(art,g[0],640,113,180,lemon,4)
        let step:CGFloat = n==5 ? 118:96, size:CGFloat = n==5 ? 118:98
        for i in 1..<n { typeLine(art,g[i],640,(n==5 ? 262:246)+step*CGFloat(i-1),size,0xfffdf9,4) }
    }
    let url = folder.appendingPathComponent(name+".jpg"); try save(art,url); return read(url.path)
}
let P = "絵/"
let a = try make("A_電話と終電",(P+"確認用/showa_S1_電話_v01.png",610,0,1330,335,1.75),(P+"C_令和の人物/C02_v01.png",693,0,1330,955,1.95),"遅れたのは")
let b = try make("B_窓ごしの二人",(P+"B_昭和の人物/B08_v01.png",590,0,1250,300,1.75),(P+"編集用/窓_反射.png",1290,0,1250,975,2.6),"ごめん")
let c = try make("C_最後のひと口",(P+"B_昭和の人物/B06_v01.png",590,0,1500,310,1.75),(P+"C_令和の人物/C10_v01.png",830,0,1180,960,1.75),"最後のひと口")

let one = read("../01/build/サムネイル_v09_春には帰る/C改_昭和と令和.jpg"), two = read("../02/build/サムネイル_v02_中央縦書き/喫茶みずいろ_サムネ_v02_中央縦書き.jpg")
// 3話の横並び。1段に1案
let w=544,h=306,gap=16,headH=52
let sheet = canvas(w*3+gap*4,(h+headH)*3+gap)
for (row,(img,label)) in [(a,"第3話 A案　電話と終電"),(b,"第3話 B案　窓ごしの二人"),(c,"第3話 C案　最後のひと口")].enumerated() {
    let y = sheet.height-(h+headH)*(row+1)
    for (i,(p,t)) in [(one,"第1話　二番線の約束"),(two,"第2話　喫茶みずいろ"),(img,label)].enumerated() {
        let x = gap+i*(w+gap); sheet.draw(p,in:CGRect(x:x,y:y,width:w,height:h))
        typeLine(sheet,t,CGFloat(x+w/2),CGFloat((h+headH)*row+28),24,i==2 ? lemon:0xfffdf9,0,"HiraginoSans-W5")
    }
}
try save(sheet,folder.appendingPathComponent("比較_3話の横並び.jpg"))
// 小さい表示。上が168px、下が120px。再生時間を模して重ねる
let small = canvas(5*(168+12)+12,94+68+36)
for (r,sw) in [168,120].enumerated() { let sh=sw*9/16
    for (i,(p,t)) in [(one,"5:35"),(two,"5:32"),(a,"6:14"),(b,"6:14"),(c,"6:14")].enumerated() {
        let x=12+i*180, y = r==0 ? small.height-12-sh : 12; small.draw(p,in:CGRect(x:x,y:y,width:sw,height:sh))
        let box=CGRect(x:x+sw-37,y:y+4,width:33,height:17); small.setFillColor(ink(0,0.82)); small.addPath(CGPath(roundedRect:box,cornerWidth:3,cornerHeight:3,transform:nil)); small.fillPath()
        typeLine(small,t,box.midX,CGFloat(small.height)-box.midY,12,0xffffff,0,"HelveticaNeue-Bold") } }
try save(small,folder.appendingPathComponent("縮小比較_再生時間あり.png"))
