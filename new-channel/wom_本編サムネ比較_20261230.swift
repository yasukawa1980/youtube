// Quiet Origins 2026-12-30. Run from the repository root with the ESD-02 mounted.
import AppKit
let base = "/Volumes/ESD-02/新チャンネル/"
let target = "new-channel/サムネ確認用/本編改善案_20261230/"
let old = [16:"wom16_投稿用_20261128/EP016_thumbnail_A_v01.jpg",24:"wom24_投稿用_20261225/EP024_thumbnail_A_v02.jpg",29:"wom29_投稿用_20261225/EP029_thumbnail_A_v02.jpg"]
let ink = NSColor(srgbRed:0.045,green:0.055,blue:0.1,alpha:1)
let gold = NSColor(srgbRed:1,green:0.84,blue:0.36,alpha:1)
let white = NSColor.white
func url(_ path:String)->URL { URL(fileURLWithPath:path) }
func photo(_ p:String)->NSImage {
 let img = NSImage(contentsOfFile:p)!
 let dims = img.representations.first!
 img.size = NSSize(width:dims.pixelsWide,height:dims.pixelsHigh)
 return img
}
func jpg(_ name:String,_ w:Int,_ h:Int, _ paint:()->Void) {
 let bitmap=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:w,pixelsHigh:h,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
 NSGraphicsContext.saveGraphicsState()
 NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:bitmap)
 NSGraphicsContext.current!.imageInterpolation = .high
 ink.setFill(); NSRect(x:0,y:0,width:w,height:h).fill()
 paint()
 NSGraphicsContext.restoreGraphicsState()
 let data=bitmap.representation(using:.jpeg,properties:[.compressionFactor:0.94])!
 precondition(data.count<1000000)
 try! data.write(to:url(target+name))
 print(name,w,h,data.count)
}
func art(_ name:String, width:CGFloat,left:CGFloat,top:CGFloat,fade:CGFloat,stop:CGFloat){
 let im=photo(base+name)
 let h=im.size.height*width/im.size.width
 im.draw(in:NSRect(x:left,y:720+top-h,width:width,height:h))
 NSGradient(starting:ink.withAlphaComponent(0),ending:ink)!.draw(from:NSPoint(x:fade,y:0),to:NSPoint(x:stop,y:0),options:.drawsAfterEndingLocation)
}
func lettering(_ t:String,_ pt:CGFloat,_ edge:CGFloat,_ top:CGFloat,_ c:NSColor,_ sw:CGFloat=8, left:Bool=false) {
 let f=NSFont(name:"Arial-Black",size:pt)!
 let s=t as NSString
 let style:[NSAttributedString.Key:Any]=[.font:f,.foregroundColor:c]
 let x=left ? edge : edge-s.size(withAttributes:style).width
 let y=720-top-f.capHeight
 let line=CTLineCreateWithAttributedString(NSAttributedString(string:t,attributes:style))
 let ctx=NSGraphicsContext.current!.cgContext
 ctx.saveGState()
 ctx.setLineJoin(.round)
 ctx.setLineWidth(2*sw)
 ctx.setStrokeColor(ink.cgColor)
 ctx.setTextDrawingMode(.stroke)
 ctx.textPosition=CGPoint(x:x,y:y)
 let outline=CTLineCreateWithAttributedString(NSAttributedString(string:t,attributes:[.font:f,.foregroundColor:ink]))
 CTLineDraw(outline,ctx)
 ctx.setTextDrawingMode(.fill)
 ctx.textPosition=CGPoint(x:x,y:y)
 CTLineDraw(line,ctx)
 ctx.restoreGState()
}
let newNames=[29:"EP029_thumbnail_A_v03.jpg",16:"EP016_サムネ案_翼.jpg",24:"EP024_サムネ案_角と歯.jpg"]
try! FileManager.default.createDirectory(at:url(target),withIntermediateDirectories:true)
for n in [29,16,24] {
 jpg(newNames[n]!,1280,720){
 switch n {
 case 29:
 art("EP029_ValentinesDay/素材/V17.jpg",width:1340,left:-24,top:61,fade:580,stop:1180)
 lettering("LOVE",163,1234,156,gold)
 lettering("BIRDS?",136,1234,314,white)
 case 16:
 art("EP016_Sirens/素材/SR01-A_met247207.jpg",width:1030,left:-392,top:138,fade:435,stop:638)
 lettering("SIRENS",147,1235,173,white)
 lettering("HAD WINGS?",94,1235,329,gold)
 default:
 art("EP024_UnicornHorn/素材/U01-B.jpg",width:1490,left:-245,top:408,fade:328,stop:985)
 lettering("HORN OR",120,1236,166,white)
 lettering("TOOTH?",144,1236,295,gold)
 }
 lettering("QUIET ORIGINS",39,41,654,white,4,left:true)
 }
}
func label(_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ c:NSColor = white) {
 (s as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:[.font:NSFont.systemFont(ofSize:size,weight:.semibold),.foregroundColor:c])
}
func tile(_ im:NSImage,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ time:String=""){
 im.draw(in:NSRect(x:x,y:y,width:w,height:h))
 if time.isEmpty {return}
 let r=NSRect(x:x+w-40,y:y+4,width:36,height:20)
 NSColor.black.withAlphaComponent(0.82).setFill()
 NSBezierPath(roundedRect:r,xRadius:4,yRadius:4).fill()
 let ts=time as NSString
 let attr:[NSAttributedString.Key:Any]=[.font:NSFont.monospacedDigitSystemFont(ofSize:12,weight:.medium),.foregroundColor:white]
 let sz=ts.size(withAttributes:attr)
 ts.draw(at:NSPoint(x:r.midX-sz.width/2,y:r.midY-sz.height/2),withAttributes:attr)
}
func pair(_ n:Int)->[NSImage] { [photo("new-channel/"+old[n]!),photo(target+newNames[n]!)] }
jpg("EP029_現行と修正版.jpg",1200,574) {
 for (i,im) in pair(29).enumerated(){
 let x=CGFloat(24+584*i)
 label(i==0 ? "現行" : "修正版",x,523,23,i==0 ? white : gold)
 tile(im,x,191,568,319.5)
 tile(im,x,43,168,95,"5:05")
 tile(im,x+300,56,120,68,"5:05")
 label("168 px",x+183,80,17)
 label("120 px",x+433,80,17)
 }
}
jpg("EP016_024_本編改善案.jpg",1160,774){
 for (j,n) in [16,24].enumerated(){
 for (i,im) in pair(n).enumerated(){
 let x=CGFloat(24+568*i), y=CGFloat(409-380*j)
 label("第\(n)話   "+(i==0 ? "現行" : "改善案"),x,y+319,21,i==0 ? white : gold)
 tile(im,x,y,544,306)
 }
 }
}
