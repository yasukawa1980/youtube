// cd video/03 && swift series_cards_v01.swift 新規出力先
// 16:9の題字・エンドカード比較用。背景、組版、透過ロゴを分ける。
import AppKit
import CoreText
import ImageIO
typealias F = CGFloat
let root = URL(fileURLWithPath:CommandLine.arguments[1], isDirectory:true)
try FileManager.default.createDirectory(at:root,withIntermediateDirectories:true)
let paper = 0xfff8e7, gold = 0xffd58b, aqua = 0xbce4eb, navy = 0x0b1b2b
let jp = "HiraMinProN-W6", en = "Palatino-Roman", it = "Palatino-Italic"
let colorSpace = CGColorSpace(name:CGColorSpace.sRGB)!
func ink(_ h:Int,_ opacity:F=1) -> CGColor {
    CGColor(srgbRed:F(h>>16)/255,green:F(h>>8 & 255)/255,blue:F(h & 255)/255,alpha:opacity)
}
func canvas(_ w:Int=1920,_ h:Int=1080)->CGContext {
    let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:colorSpace,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    c.interpolationQuality = .high
    return c
}
func save(_ c:CGContext,_ name:String) throws {
    let data=NSMutableData(), jpeg=name.hasSuffix(".jpg")
    let dst=CGImageDestinationCreateWithData(data,(jpeg ? "public.jpeg" : "public.png") as CFString,1,nil)!
    CGImageDestinationAddImage(dst,c.makeImage()!,[kCGImageDestinationLossyCompressionQuality:0.96] as CFDictionary)
    precondition(CGImageDestinationFinalize(dst))
    try (data as Data).write(to:root.appendingPathComponent(name),options:.withoutOverwriting)
    print(name,c.width,c.height,data.length)
}
func place(_ c:CGContext,_ path:String) {
    let source=CGImageSourceCreateWithURL(URL(fileURLWithPath:path) as CFURL,nil)!
    let p=CGImageSourceCreateImageAtIndex(source,0,nil)!
    let w=F(p.width),h=F(p.height),s=max(1920/w,1080/h)
    c.draw(p,in:CGRect(x:(1920-w*s)/2,y:(1080-h*s)/2,width:w*s,height:h*s))
}
func fade(_ c:CGContext,_ start:F,_ stop:F,_ strength:F) {
    let grad=CGGradient(colorsSpace:colorSpace,colors:[ink(0x03101e,strength),ink(0x03101e,0)] as CFArray,locations:[0,1])!
    c.drawLinearGradient(grad,start:CGPoint(x:0,y:start),end:CGPoint(x:0,y:stop),options:[.drawsBeforeStartLocation])
}
func txt(_ c:CGContext,_ word:String,_ x:F,_ y:F,_ size:F,_ color:Int=paper,_ spacing:F=0,_ face:String=jp,_ shadow:Bool=true) {
    let f=CTFontCreateWithName(face as CFString,size,nil)
    let row=CTLineCreateWithAttributedString(NSAttributedString(string:word,attributes:[.font:f,.kern:spacing,NSAttributedString.Key(kCTForegroundColorFromContextAttributeName as String):true]))
    let b=CTLineGetBoundsWithOptions(row,[.useGlyphPathBounds])
    c.saveGState()
    if shadow { c.setShadow(offset:CGSize(width:0,height:-3),blur:9,color:ink(0x020c14,0.95)) }
    c.setFillColor(ink(color)); c.textMatrix = .identity
    c.textPosition=CGPoint(x:x-b.midX,y:y-b.midY); CTLineDraw(row,c); c.restoreGState()
}
func path(_ c:CGContext,_ points:[(F,F)],_ h:Int=paper,_ w:F=3) {
    c.setStrokeColor(ink(h)); c.setLineWidth(w); c.setLineJoin(.round); c.setLineCap(.round)
    for (i,p) in points.enumerated() {
        let pt=CGPoint(x:p.0,y:p.1)
        if i==0 { c.move(to:pt) } else { c.addLine(to:pt) }
    }
    c.strokePath()
}
func dot(_ c:CGContext,_ x:F,_ y:F,_ r:F,_ color:Int) {
    c.setFillColor(ink(color)); c.fillEllipse(in:CGRect(x:x-r,y:y-r,width:r*2,height:r*2))
}
// 切妻の駅舎、時計、三つの灯りと二本のレール。
func station(_ c:CGContext,_ x:F,_ y:F,_ scale:F) {
    c.saveGState(); c.translateBy(x:x,y:y); c.scaleBy(x:scale,y:scale)
    path(c,[(-89,-23),(-89,9),(-44,9),(0,47),(44,9),(89,9),(89,-23)],paper,3.8)
    path(c,[(-101,6),(-89,20),(-52,20), (0,62),(52,20),(89,20),(101,6)],aqua,4)
    path(c,[(-49,10),(-49,-23),(49,-23),(49,10)],paper,3)
    for i in [-1,0,1] {
        c.setFillColor(ink(gold)); c.fill(CGRect(x:F(i*23)-7,y:-22,width:14,height:24))
    }
    for i:F in [-69,69] { path(c,[(i,9),(i,-22)],paper,3) }
    dot(c,0,22,11,paper);path(c,[(0,29),(0,22),(5,19)],navy,2)
    path(c,[(-143,-24),(143,-24)],aqua,3.5); path(c,[(-79,-35),(79,-35)],aqua,2)
    for i:F in [-147,147] { dot(c,i,-24,5.4,gold) }
    c.restoreGState()
}
func brand(_ c:CGContext,_ x:F,_ y:F,_ scale:F) {
    c.saveGState(); c.translateBy(x:x,y:y); c.scaleBy(x:scale,y:scale)
    station(c,0,115,0.95)
    txt(c,"みずいろ商店街の歌",0,0,96,paper,8)
    txt(c,"Stories from Mizuiro",0,-97,48,gold,3.6,it)
    c.restoreGState()
}
func panel(_ c:CGContext,_ x:F,_ y:F,_ w:F,_ h:F,_ r:F,_ fill:Int) {
    c.setFillColor(ink(fill)); c.addPath(CGPath(roundedRect:CGRect(x:x,y:y,width:w,height:h),cornerWidth:r,cornerHeight:r,transform:nil));c.fillPath()
}
func sign(_ c:CGContext) {
    c.saveGState(); c.translateBy(x:493,y:806); c.scaleBy(x:0.90,y:0.90)
    let teal=0x265665
    for x:F in [-224,224] {
        panel(c,x-7,90,14,230,1,0x16222b);panel(c,x-5,90,3,230,1,0x57616a)
    }
    c.saveGState(); c.setShadow(offset:CGSize(width:2,height:-7),blur:14,color:ink(0x030b14,0.84))
    panel(c,-317,-113,634,226,12,0x111e29);c.restoreGState()
    panel(c,-311,-105,622,212,8,0x899593);panel(c,-309,-101,618,206,7,teal)
    panel(c,-303,-95,606,194,5,0xfff3d9)
    c.saveGState()
    c.clip(to:CGRect(x:-303,y:-95,width:606,height:194))
    let light=CGGradient(colorsSpace:colorSpace,colors:[ink(0x3d5668,0.34),ink(0x734420,0.05),ink(0xffcd94,0.27)] as CFArray,locations:[0,0.65,1])!
    c.drawLinearGradient(light,start:CGPoint(x:-290,y:-110),end:CGPoint(x:300,y:100),options:[.drawsBeforeStartLocation,.drawsAfterEndLocation])
    c.restoreGState()
    txt(c,"みずいろ",0,38,89,0x122e3d,14,"HiraKakuProN-W6",false)
    path(c,[(-301,-23),(301,-23)],teal,12);dot(c,0,-23,15,teal);dot(c,0,-23,7,0xffeabb)
    txt(c,"MIZUIRO",0,-61,31,teal,6,"AvenirNext-DemiBold",false)
    for x:F in [-284,284] { for y:F in [-75,78] { dot(c,x,y,4,0x7d8176);path(c,[(x-2,y+1),(x+2,y-1)],0x454842,1) } }
    c.restoreGState()
}
let name="終電のレモンソーダ",sub="Lemon Soda on the Last Train"
func episode(_ c:CGContext,_ y:F) {
    txt(c,"第三話",960,y,42,gold,10)
    for d:F in [-1,1] {
        path(c,[(960+106*d,y),(960+235*d,y)],gold,1.6);dot(c,960+106*d,y,4.5,gold)
    }
}
func layers(_ kind:Int,_ c:CGContext) {
    switch kind {
    case 0:
        sign(c)
        station(c,594,372,0.59)
        txt(c,"みずいろ商店街の歌",950,374,49,paper,4)
        path(c,[(1222,352),(1222,396)],gold,1.6)
        txt(c,"第三話",1335,374,44,gold,7)
        txt(c,name,960,228,123,paper,6)
        txt(c,sub,960,97,49,paper,2.3,it)
    case 1:
        brand(c,960,868,0.74)
        episode(c,389)
        txt(c,name,960,239,128,paper,7)
        txt(c,sub,960,105,51,paper,2,it)
    case 2:
        brand(c,960,259,0.86)
        txt(c,"Whispers of Japan",960,86,38,paper,3,en)
    default:
        brand(c,960,480,1.13)
        txt(c,"Whispers of Japan",960,100,39,paper,3,en)
    }
}
let sources=["編集用/A15_月なし","A_風景小道具/A22_v01","冬の朝_みずいろ商店街_v01","編集用/d01_yukiasa_夜明け前"]
let ids=["OP1_駅名標","OP2_雪の終電","ED1_朝の商店街","ED2_夜明け前"]
let sheet=canvas(1968,1200)
sheet.setFillColor(ink(0x091423));sheet.fill(CGRect(x:0,y:0,width:1968,height:1200))
for i in 0...3 {
    let art=canvas(), type=canvas()
    place(art,"絵/"+sources[i]+".png")
    fade(art,0,[684,540,516,790][i],[0.94,0.87,0.86,0.78][i])
    if i==1 {fade(art,1080,682,0.61)}
    layers(i,type);let overlay=type.makeImage()!
    art.draw(overlay,in:CGRect(x:0,y:0,width:1920,height:1080))
    try save(art,ids[i]+".jpg");try save(type,ids[i]+"_文字.png")
    let x:F=i%2==0 ? 16 : 992, y:F=i<2 ? 609 : 11
    sheet.draw(art.makeImage()!,in:CGRect(x:x,y:y,width:960,height:540))
    txt(sheet,ids[i].replacingOccurrences(of:"_",with:"    "),x+480,y+565,26,paper,1.8,jp,false)
}
let logo=canvas(1920,720);brand(logo,960,322,1.86)
try save(logo,"共通ロゴ_透過.png");try save(sheet,"比較_冒頭と結び.jpg")
