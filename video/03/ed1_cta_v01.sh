#!/bin/bash
# 第3話 ED1 と登録案内Aの静止画比較。既存の組版とv03に使った原寸レイヤーを使用。
# bash video/03/ed1_cta_v01.sh [新規出力先（video/03基準）]
set -euo pipefail
cd "$(dirname "$0")"
out=${1:-build/ED1_登録案内比較_v01}
mkdir "$out"
{
  sed '/^let sheet=canvas/,$d' series_cards_v01.swift
  cat <<'SWIFT'
let base = "build/第3話_試写v03/_work/ED1_朝の商店街_"
let current=canvas(), card=canvas(), overlay=canvas()
place(current,base+"full.png")
place(card,base+"clean.png")
let rect=CGRect(x:0,y:0,width:1920,height:1080)
// 文字と店の看板を離す。題字を上げた範囲だけ陰影を補う。
fade(overlay,338,697,0.43)
brand(overlay,960,438,0.785)
txt(overlay,"この街の物語を気に入っていただけたら、",974,272,52,paper,2.1)
let message="チャンネル登録と高評価をお願いします。"
let line=NSMutableAttributedString(string:message,attributes:[
  .font:CTFontCreateWithName(jp as CFString,58,nil), .kern:2.2,
  NSAttributedString.Key(kCTForegroundColorAttributeName as String): ink(paper)])
for word in ["チャンネル登録","高評価"] {
    line.addAttribute(NSAttributedString.Key(kCTForegroundColorAttributeName as String),
                      value:ink(gold),range:(message as NSString).range(of:word))
}
let row=CTLineCreateWithAttributedString(line)
let bounds=CTLineGetBoundsWithOptions(row,[.useGlyphPathBounds])
overlay.saveGState()
overlay.setShadow(offset:CGSize(width:0,height:-3),blur:9,color:ink(0x020c14,0.95))
overlay.textMatrix = .identity
overlay.textPosition=CGPoint(x:974-bounds.midX,y:187-bounds.midY)
CTLineDraw(row,overlay)
overlay.restoreGState()
txt(overlay,"Whispers of Japan",960,86,38,paper,3,en)
card.draw(overlay.makeImage()!,in:rect)
try save(overlay,"ED1_A_組版透過.png")
try save(card,"ED1_A_登録案内入り.png")
try save(card,"ED1_A_登録案内入り.jpg")
let pair=[current.makeImage()!,card.makeImage()!]
for compact in [false,true] {
    let width=compact ? 384 : 960, height=width*9/16
    let gap=compact ? 8 : 18, header=compact ? 36 : 72
    let page=canvas(2*width+3*gap,height+header+gap)
    page.setFillColor(ink(0x0a1725))
    page.fill(CGRect(x:0,y:0,width:page.width,height:page.height))
    for i in 0...1 {
        let x=gap+i*(width+gap)
        page.draw(pair[i],in:CGRect(x:x,y:gap,width:width,height:height))
        txt(page,["現行版　v03","A案　登録案内入り"][i],F(x+width/2),F(gap+height+header/2),
            compact ? 15 : 31,i==0 ? paper : gold,compact ? 0.7 : 2,jp,false)
    }
    try save(page,compact ? "縮小比較_各384px.png" : "比較_現行版と登録案内入り.jpg")
}
SWIFT
} | swift -module-cache-path /private/tmp/mizuiro_swift_cache - "$out"
