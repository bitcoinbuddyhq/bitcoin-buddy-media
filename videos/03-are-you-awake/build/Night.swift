// The Bitcoin Friend • a 48 second study for Bitcoin Buddy
// Compile with swiftc -O on macOS. Pass timestamps for stills, or no arguments for raw RGBA video.
import Foundation
import CoreGraphics
import CoreText
import ImageIO
import AppKit

typealias D = Double
typealias P = CGPoint
let pi = D.pi, tau = 2 * pi, side = 1080, fps = 30, runtime = 48
let white = 0xfff9ed, ink = 0x0a1124, blue = 0x336bea, orange = 0xffac55, dim = 0xc2cbe1
let cs = CGColorSpaceCreateDeviceRGB()
func surface() -> CGContext {
    let x = CGContext(data:nil,width:side,height:side,bitsPerComponent:8,bytesPerRow:side*4,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    x.translateBy(x:0,y:D(side)); x.scaleBy(x:1,y:-1)
    x.setShouldAntialias(true); x.setLineCap(.round); x.setLineJoin(.round)
    return x
}
var g = surface()
func rgb(_ hex:Int, _ a:D=1) -> CGColor {
    CGColor(red:D((hex >> 16)&255)/255,green:D((hex >> 8)&255)/255,blue:D(hex&255)/255,alpha:a)
}
func p(_ x:D,_ y:D)->P { P(x:x,y:y) }
func rect(_ x:D,_ y:D,_ w:D,_ h:D)->CGRect { CGRect(x:x,y:y,width:w,height:h) }
func box(_ x:D,_ y:D,_ w:D,_ h:D,_ r:D,_ c:Int,_ a:D=1,_ outline:Int?=nil,_ oa:D=0.18) {
    let path=CGPath(roundedRect:rect(x,y,w,h),cornerWidth:r,cornerHeight:r,transform:nil)
    g.setFillColor(rgb(c,a));g.addPath(path);g.fillPath()
    if let v=outline {g.setStrokeColor(rgb(v,oa));g.setLineWidth(1.8);g.addPath(path);g.strokePath()}
}
func disc(_ x:D,_ y:D,_ r:D,_ c:Int,_ a:D=1) {
    g.setFillColor(rgb(c,a));g.fillEllipse(in:rect(x-r,y-r,r*2,r*2))
}
func circle(_ x:D,_ y:D,_ r:D,_ c:Int,_ w:D=2,_ a:D=1) {
    g.setLineWidth(w);g.setStrokeColor(rgb(c,a));g.strokeEllipse(in:rect(x-r,y-r,r*2,r*2))
}
func line(_ x:D,_ y:D,_ x2:D,_ y2:D,_ w:D,_ c:Int,_ a:D=1){
    g.setStrokeColor(rgb(c,a));g.setLineWidth(w);g.move(to:p(x,y));g.addLine(to:p(x2,y2));g.strokePath()
}
func poly(_ pairs:[(D,D)],_ c:Int,_ a:D=1){
    g.beginPath();g.move(to:p(pairs[0].0,pairs[0].1))
    for (x,y) in pairs.dropFirst(){g.addLine(to:p(x,y))}
    g.closePath();g.setFillColor(rgb(c,a));g.fillPath()
}
func sat(_ q:D)->D {min(1,max(0,q))}
func mix(_ a:D,_ b:D,_ t:D) ->D { a+(b-a)*t }
func ramp(_ t:D,_ a:D,_ b:D)->D {sat((t-a)/(b-a))}
func ease(_ t:D,_ a:D,_ b:D)->D {let s=ramp(t,a,b);return s*s*(3-2*s)}
func out(_ t:D,_ a:D,_ d:D=0.5)->D {let y=1-ramp(t,a,a+d);return 1-y*y*y*y}
func pop(_ t:D,_ a:D,_ d:D=0.44)->D {let y=ramp(t,a,a+d)-1;return 1+2.14*y*y*y+1.14*y*y}
func layer(_ x:D=0,_ y:D=0,_ s:D=1,_ alpha:D=1,_ angle:D=0,_ draw:()->Void) {
    if alpha<0.001 || s<=0 {return}
    g.saveGState();g.translateBy(x:x,y:y);g.scaleBy(x:s,y:s)
    if angle != 0 {g.rotate(by:angle)}
    if alpha<0.999 {g.setAlpha(sat(alpha));g.beginTransparencyLayer(auxiliaryInfo:nil)}
    draw()
    if alpha<0.999 {g.endTransparencyLayer()}
    g.restoreGState()
}
func glow(_ x:D,_ y:D,_ r:D,_ color:Int,_ alpha:D){
    let grad=CGGradient(colorsSpace:cs, colors:[rgb(color,alpha),rgb(color,0.33*alpha),rgb(color,0)] as CFArray,locations:[0,0.42,1])!
    g.drawRadialGradient(grad,startCenter:p(x,y),startRadius:0,endCenter:p(x,y),endRadius:r,options:[])
}
func blend(_ u:Int,_ v:Int,_ t:D)->Int {
    var k=0
    for j in [16,8,0] {k |= Int(mix(D((u>>j)&255),D((v>>j)&255),t)) << j}
    return k
}
let regular=0, med=1, bold=2, heavy=3, light=4, serif=5, tab=6, thin=7, book=8
var texts=[String:CTLine]()
func ct(_ txt:String,_ fs:D,_ weight:Int,_ c:Int,_ kern:D) ->CTLine {
    let id="\(txt)\(fs)_\(weight)_\(c)_\(kern)"
    if let l=texts[id] {return l}
    let font:NSFont
    switch weight {
    case serif: font=NSFont(name:"Georgia-Italic",size:fs)!
    case book: font=NSFont(name:"Georgia",size:fs)!
    case tab: font=NSFont.monospacedDigitSystemFont(ofSize:fs,weight:.regular)
    default:
        let list:[NSFont.Weight]=[.regular,.medium,.semibold,.bold,.light,.medium,.regular,.thin]
        font=NSFont.systemFont(ofSize:fs,weight:list[weight])
    }
    let str = NSAttributedString(string:txt,attributes:[.font:font,.foregroundColor:NSColor(cgColor:rgb(c))!,.kern:kern])
    let l=CTLineCreateWithAttributedString(str)
    texts[id]=l
    return l
}
func width(_ txt:String,_ fs:D,_ weight:Int=regular,_ kern:D=0)->D {
    CTLineGetTypographicBounds(ct(txt,fs,weight,white,kern),nil,nil,nil)
}
func label(_ txt:String,_ x:D,_ y:D,_ fs:D,_ weight:Int=regular,_ c:Int=white,_ align:D=0,_ kern:D=0,_ maxWidth:D=1080) {
    let l=ct(txt,fs,weight,c,kern)
    let w=CTLineGetTypographicBounds(l,nil,nil,nil)
    let sc=min(1,maxWidth/max(1,w))
    g.saveGState()
    g.translateBy(x:x-align*w*sc,y:y);g.scaleBy(x:sc,y:-sc)
    g.textMatrix = .identity;g.textPosition = .zero
    CTLineDraw(l,g)
    g.restoreGState()
}
func rise(_ str:String,_ y:D,_ fs:D,_ weight:Int,_ c:Int,_ t:D,_ st:D,_ ker:D = -1.5,_ maxWidth:D=974) {
    let k=out(t,st,0.55)
    layer(0,48*(1-k),1,ease(t,st,st+0.3)){
        label(str,540,y,fs,weight,c,0.5,ker,maxWidth)
    }
}
struct RNG {
    var state:UInt64
    mutating func next()->D {
        state=state &* 6364136223846793005 &+ 1442695040888963407
        return D(state >> 32)/4294967296
    }
}
func texture(_ amount:Int) {
    var rng=RNG(state:432154)
    let buf=g.data!.assumingMemoryBound(to:UInt8.self)
    for i in 0..<(side*side){
        let n=Int((rng.next()+rng.next()-1)*D(amount))
        for j in 0...2 {buf[4*i+j]=UInt8(clamping:Int(buf[4*i+j])+n)}
    }
}
func bitmap(_ img:CGImage) {
    g.saveGState();g.translateBy(x:0,y:1080);g.scaleBy(x:1,y:-1)
    g.draw(img,in:rect(0,0,1080,1080));g.restoreGState()
}
func sky(_ mode:Int)->CGImage {
    let main=g;g=surface()
    let colors = mode == 0 ? [0x070e26,0x162956,0x45559a,0xdf8878,0xfcb368] :
                 mode == 1 ? [0x090e1b,0x0d162e,0x131f3c,0x172647,0x203059] :
                 [0x080d1d,0x10192f,0x272649,0x75405b,0xf89b6b]
    let grad = CGGradient(colorsSpace:cs,colors:colors.map{rgb($0)} as CFArray,locations:[0,0.39,0.64,0.82,1])!
    g.drawLinearGradient(grad,start:p(560,0),end:p(485,1010),options:[.drawsBeforeStartLocation,.drawsAfterEndLocation])
    var rng=RNG(state:24)
    if mode == 0 {
        glow(827,195,324,0x95b5ff,0.21)
        glow(853,184,110,0xffdb96,0.16)
        // The sickle of a moon
        g.move(to:p(876,105))
        g.addCurve(to:p(913,224),control1:p(795,115),control2:p(827,259))
        g.addCurve(to:p(876,105),control1:p(848,224),control2:p(830,145))
        g.setFillColor(rgb(0xffe6af));g.fillPath()
        for _ in 0..<23 {
            let y=640+230*rng.next(),x=1080*rng.next()
            let w=140+550*rng.next()
            poly([(x-w,y+2),(x,y-5-15*rng.next()),(x+w*0.4,y-2),(x+12,y+3)],0xe3b1c4,0.065)
        }
    }
    for _ in 0..<(mode==0 ? 375:155) {
        let x=rng.next()*1080,y=rng.next()*(mode==0 ? 722:1040)
        let s=rng.next()
        disc(x,y,0.65+s*s*1.85,white,(0.12+0.63*rng.next())*(mode==0 ? 1:0.38))
    }
    if mode != 1 {
        for row in 0...2 {
            var x:D = -65
            let fill = [0x4b4670,0x222445,0x0b1127][row]
            while x<1080 {
                let w=36+55*rng.next()+D(row)*29
                let h=780+D(row)*84+107*rng.next()+27*sin(x/55)
                box(x,h,w+2,1081-h,0,fill)
                if rng.next()>0.3 {
                    let k=6+15*rng.next()
                    box(x+w*0.19,h-k,w*0.53,k+1,0,fill)
                    if rng.next()>0.4 {line(x+w*0.37,h-k,x+w*0.37,h-k-46,2.5,fill)}
                }
                let ww=5+4*D(row)
                var wx=x+12
                while wx<x+w-ww-4 {
                    var wy=h+13
                    while wy<1080 {
                        let l=rng.next()
                        if l<0.31 {
                            box(wx,wy,ww,ww*1.5,0,l>0.15 ? 0xffb467 : 0xffeaaf,0.27+0.57*rng.next())
                        } else if l<0.44 {box(wx,wy,ww,ww*1.5,0,0x9da4d4,0.14)}
                        wy += ww*1.5+9+D(row)*3
                    }
                    wx+=ww+7+4*D(row)
                }
                x+=w
            }
        }
        let roof=0x070c1c
        // The single lit attic
        poly([(584,963),(837,771),(1095,958),(1095,1100),(584,1100)],roof)
        box(956,787,54,141,0,roof);box(947,778,73,14,0,roof)
        line(590,949,837,763,15,roof);line(837,763,1096,954,15,roof)
        line(598,933,837,754,3,0xd98768,0.67)
        glow(838,927,149,0xff8433,0.31)
        box(785,870,104,106,1,0xffad53)
        box(795,878,84,91,0,0xffdf94)
        line(837,869,837,977,7,roof);line(785,912,889,912,7,roof)
        box(771,973,131,8,1,roof)
        line(102,1020,102,779,5,roof)
        for j in 0...3 {let d=D(j)*21;line(47,781+d,149,758+d,4,roof)}
        for off:D in [0,34] {
            g.setStrokeColor(rgb(roof));g.setLineWidth(3)
            g.move(to:p(-10,842+off));g.addQuadCurve(to:p(102,881+off),control:p(54,883+off))
            g.addQuadCurve(to:p(782,938+off),control:p(402,1056+off));g.strokePath()
        }
    }
    texture(13)
    let img=g.makeImage()!
    g=main
    return img
}
let night=sky(0), dark=sky(1), warm=sky(2)
let names=["Mum","Sam","Priya","Joe","Lucy","Tom","Jack","Sophie","Grace","Emma","Olivia","Harry"]
let cols=[0x6e4680,0x067576,0x8155bc,0xab4925,0x3a53b5,0x8d4254,0x305b88,0xa45639,0x357771,0xc16978,0x755a9b,0x5d65b8]
let asks=["Saw the bitcoin crash.\nAre you awake?", "I’m down 50%. What do I do?", "Should I sell?", "Mate. You seeing this?", "Can you call me?", "I can’t sleep.", "Is it going to zero?", "Is this the dip you meant?", "You up?", "What’s happening?", "I’m actually scared.", "Any idea what’s going on?"]
let arrivals:[D]=[-0.14,2.44,3.26,3.89,4.27,4.57,4.81,5.02,5.18,5.32,5.44,5.55]
func avatar(_ i:Int,_ x:D,_ y:D,_ r:D) {
    layer(x,y,r/54) {
        disc(0,0,54,cols[i])
        if i==0 {
            // Mum's favourite flower
            for j in 0..<9 {
                layer(0,0,1,1,D(j)*tau/9){
                    g.setFillColor(rgb(0xffe6c6));g.fillEllipse(in:rect(-10,-43,20,38))
                }
            }
            disc(0,0,15,0xffa12d)
            disc(-4,-4,6,0xffc44f)
        } else {
            label(String(names[i].first!),0,21,57,med,white,0.5)
        }
    }
}
func star(_ x:D,_ y:D,_ r:D,_ a:D=1){
    layer(x,y,r/10,a) {
        g.move(to:p(0,-11))
        for (x,y) in [(8.0,0.0),(0.0,11.0),(-8.0,0.0),(0.0,-11.0)] {g.addQuadCurve(to:p(x,y),control:p(0,0))}
        g.setFillColor(rgb(0xffebbe));g.fillPath()
    }
}
func bb(_ x:D,_ y:D,_ r:D){
    layer(x,y,r/68) {
        box(-68,-68,136,136,35,0xff9c36)
        label("BB",0,26,73,heavy,0x101422,0.5,-6.4)
    }
}
// A generic message icon, not an app's logo.
func chatBadge(_ x:D,_ y:D,_ r:D) {
    layer(x,y,r/20){
        disc(0,0,20,blue)
        box(-11.5,-10,23,16,4.5,white)
        poly([(-7,5),(1,5),(-7,12)],white)
        line(-6,-4.6,6,-4.6,2.2,blue);line(-6,0.6,2,0.6,2.2,blue)
    }
}
func alert(_ n:Int,_ y:D,_ zoom:D,_ a:D){
    let h:D=n==0 ? 236:182
    layer(540,y,zoom,a){
        g.saveGState()
        g.setShadow(offset:CGSize(width:0,height:10),blur:26,color:rgb(0x080e21,0.32))
        box(-467,0,934,h,52,0x1a2138,0.988,white,0.22)
        g.restoreGState()
        avatar(n,-371,h*0.5,62)
        chatBadge(-328,h*0.5+42,23)
        label(names[n],-270,71,50,bold)
        label("now",419,65,34,regular,dim,1)
        let lines=asks[n].components(separatedBy:"\n")
        for (j,s) in lines.enumerated(){label(s,-270,136+D(j)*56,46,regular,white,0,-0.35,700)}
    }
}
func notifications(_ t:D) {
    let push=1+0.032*ease(t,0,5.7)
    layer(540,540,push) {
        g.translateBy(x:-540,y:-540);bitmap(night)
        for (i,s) in [(126.0,257.0),(917,392),(665,80),(326,705),(217,123)].enumerated(){
            star(s.0,s.1,Double(10+i),0.73+0.27*sin(t*2.7+D(i)))
        }
        // Time, then the interruption
        label("2:13",505,324,260,light,white,0.5,-10)
        label("AM",759,319,48,med,white,0,-0.5)
        for (n,start) in arrivals.enumerated() where t>=start {
            var age:D=0
            for newer in arrivals.dropFirst(n+1) {age += out(t,newer,0.37)}
            let z=out(t,start,0.44)
            let a=ease(t,start-0.055,start+0.135)*(1-ease(age,2.2,3.95))
            if a<=0.001 {continue}
            let y=413+age*193-(1-z)*97
            alert(n,y,(0.95+0.05*pop(t,start))*(1-age*0.035),a)
        }
    }
}
func card(_ t:D) {
    bitmap(dark)
    let enter=out(t,5.78,0.6)
    let shift=out(t,7.65,0.62)
    layer(540,539-65*shift,1+0.02*(t-6.0)/4.4) {
        g.translateBy(x:-540,y:-540)
        rise("You helped",465,103,bold,white,t,5.72,-3.1)
        let s1="12 people",s2=" buy bitcoin."
        let w1=width(s1,90,bold,-2.8), w2=width(s2,90,bold,-2.8)
        let x=540-0.5*(w1+w2)
        layer(0,33*(1-enter),1,ease(t,5.87,6.11)) {
            label(s1,x,578,90,bold,orange,0,-2.8)
            label(s2,x+w1,578,90,bold,white,0,-2.8)
        }
        rise("They all have your number.",742,71,serif,white,t,7.72,-2.1,972)
    }
}
func intro(_ t:D) {
    bitmap(dark)
    glow(540,278,449,0x92583d,0.18)
    let k=pop(t,10.18,0.62)
    let shift=out(t,12.36,0.6)
    layer(0,76*(1-shift),1,1) {
        bb(540,236,91*max(0.001,k))
        rise("Bitcoin Buddy",477,110,heavy,white,t,10.28,-4)
        rise("A Signal bot you run yourself.",577,56,med,orange,t,10.66,-1.2)
        rise("When friends buy bitcoin from you,",767,51,regular,white,t,12.39,-0.55)
        rise("it tracks orders and payments.",837,51,regular,white,t,12.48,-0.55)
    }
}
// Screen recreations use the current Friends > Announce copy from the bot.
// Navigation into Announce is elided and time is compressed.
func header(_ mum:Bool) {
    box(0,0,1080,184,0,0x121a30)
    line(0,183,1080,183,2,0x52688c,0.35)
    line(82,65,53,94,6,white);line(53,94,82,123,6,white)
    if mum {
        avatar(0,201,93,57)
    } else {
        disc(201,93,57,0x3066ca)
        box(181,65,40,55,5,0xddeaff)
        for i in 0..<3 {line(189,81+D(i)*12,211-D(i==2 ? 8:0),81+D(i)*12,3,0x2c589f)}
    }
    label(mum ? "Mum":"Note to Self",294,111,56,bold,white,0,-1)
    for i in -1...1 {disc(995,95+D(i)*22,5,white)}
    if mum {
        // Handset
        layer(875,93,1,1,-0.03) {
            g.setStrokeColor(rgb(white));g.setLineWidth(10)
            g.move(to:p(-28,-23));g.addCurve(to:p(27,27),control1:p(-27,0),control2:p(5,28));g.strokePath()
            layer(-23,-19,1,1,-0.5){box(-9,-15,20,30,6,white)}
            layer(19,21,1,1,0.45){box(-15,-9,30,20,6,white)}
        }
    }
}
func composer(_ text:String=""){
    box(45,924,833,116,58,0x222d46,1,white,0.09)
    circle(110,982,27,dim,3);disc(100,975,3.1,dim);disc(120,975,3.1,dim)
    g.setStrokeColor(rgb(dim));g.setLineWidth(3)
    g.move(to:p(99,988));g.addQuadCurve(to:p(121,988),control:p(110,1002));g.strokePath()
    label(text.isEmpty ? "Message":text,170,999,46,regular,text.isEmpty ? 0xa3b0c9:white)
    disc(974,982,58,blue)
    if text.isEmpty {
        box(964,954,20,37,10,white)
        g.setStrokeColor(rgb(white));g.setLineWidth(4)
        g.addArc(center:p(974,979),radius:19,startAngle:0,endAngle:pi,clockwise:false);g.strokePath()
        line(974,999,974,1008,4,white)
    } else {poly([(951,958),(1006,982),(951,1006),(951,986),(979,982),(951,978)],white)}
}
// These line breaks are shared by the draft, the confirmation and Mum’s chat.
let announcement = [
    "I’m up. I’m following the crash.",
    "I don’t know yet what caused it.",
    "I’ll keep you posted.",
    "Call me if you’re worried."
]
let announceWidth:D = 883, announceHeight = 92+61*D(announcement.count)
let lineStarts:[D] = [16.08,17.20,19.74,20.36]
let lineEnds:[D] = [16.88,18.50,20.33,21.04]

func announcementBubble(_ y:D, _ stamp:String, _ t:D? = nil) {
    // Hold the completed lines while the rest of the message is typed.
    var count=999
    if let time=t, time<21.16 {
        count=0
        for (i,str) in announcement.enumerated() {
            if time<lineEnds[i] {
                count+=Int(D(str.count)*ramp(time,lineStarts[i],lineEnds[i]))
                break
            }
            count+=str.count
            if i+1 == announcement.count || time<lineStarts[i+1] {break}
            count+=1
        }
    }
    bubble(true,y,announceWidth,announceHeight,announcement,52,61,count == 999 ? stamp : "",count)
}

func bubble(_ right:Bool,_ y:D,_ w:D,_ h:D,_ content:[String],_ size:D,_ lineHeight:D,_ stamp:String="",_ count:Int=999,_ r:D=43) {
    let left=right ? 1026-w : 54
    let fill=right ? 0x3166dc:0x2a3550
    box(left,y,w,h,r,fill)
    var remaining=count
    for (i,str) in content.enumerated() {
        let sub=String(str.prefix(max(0,remaining)))
        let base=y+size+23+D(i)*lineHeight
        label(sub,left+42,base,size,regular,white,0,-0.45,w-78)
        if remaining>=0 && remaining<=str.count && count != 999 {
            let x=left+47+width(sub,size,regular,-0.45)
            line(x,base-size*0.84,x,base+5,3,white)
        }
        remaining -= str.count+1
    }
    if !stamp.isEmpty {
        label(stamp,left+w-(right ? 94:36),y+h-25,30,regular,right ? 0xdfe9ff:dim,1)
        if right {
            for xx:D in [left+w-65,left+w-50] {
                line(xx-10,y+h-35,xx-3,y+h-28,3,white)
                line(xx-3,y+h-28,xx+12,y+h-45,3,white)
            }
        }
    }
}
func bot(_ t:D) {
    bitmap(dark)
    let scroll1=out(t,21.82,0.44), scroll2=out(t,22.72,0.29)
    let scroll3=out(t,23.12,0.43), scroll4=out(t,25.07,0.31)
    let confirm=["3/3 Confirm this announcement.","Announcement:"] + announcement +
                ["No file","Recipients: 12","1. Confirm","0. Go back"]
    let row:D=52, confirmHeight=D(confirm.count)*row+48
    let fileY=441+announceHeight, skipY=fileY+298, confirmY=skipY+119
    // Each reply lands with its bottom edge at 879, just above the composer.
    // While the file menu is open, the first prompt sits fully under the header.
    let travel=(fileY+278-879)*scroll1 + 119*scroll2 + (confirmHeight+20)*scroll3 + 119*scroll4
        + 36*(scroll1-scroll3)
    layer {
        g.clip(to:rect(0,184,1080,728))
        layer(0,35*(1-out(t,15.68,0.52))-travel) {
            bubble(false,212,827,184,["1/3 Enter the announcement.","0. Go back"],52,63)
            layer(0,35*(1-out(t,16.00)),1,ease(t,16.00,16.18)) {
                announcementBubble(421,"2:14 AM",t)
            }
            if t>=21.82 {bubble(false,fileY,785,278,["2/3 Add a file? You can skip it.","1. Enter","2. Skip","0. Go back"],48,56)}
            if t>=22.72 {bubble(true,skipY,126,99,["2"],54,56)}
            if t>=23.12 {
                bubble(false,confirmY,845,confirmHeight,confirm,42,row)
                let hl=out(t,23.61,0.47)
                if hl>0 {
                    let baseline=confirmY+65+row*D(confirm.count-3)
                    layer(0,0,1,hl) {
                        let w=width("Recipients: 12",42,bold,-0.45)
                        box(80,baseline-38,w+35,49,11,orange)
                        label("Recipients: 12",96,baseline,42,bold,ink,0,-0.45)
                    }
                }
            }
            if t>=25.07 {bubble(true,confirmY+confirmHeight+20,126,99,["1"],54,56)}
        }
    }
    composer(t>22.46 && t<22.72 ? "2":(t>24.69 && t<25.07 ? "1":""))
    header(false)
    if t>25.41 {disc(963,819,1460*ease(t,25.41,25.74),0x0e1930)}
}

func fan(_ t:D) {
    bitmap(dark)
    rise("One message.",136,79,bold,white,t,22.65,-2.4)
    rise("12 private Signal chats.",228,71,serif,orange,t,23.48,-1.7)
    let k=out(t,22.58,0.56)
    let mid:D=652, radius:D=301
    let scale=0.97+(t-22.65)*0.012
    layer(540,mid,scale,1) {
        glow(0,0,435,0x4163ca,0.23)
        circle(0,0,radius,orange,3,k*0.75)
        for j in 0..<12 {
            let i=(j+1)%12
            let angle=tau*D(i)/12-pi/2
            let x=cos(angle)*radius, y=sin(angle)*radius
            let start=22.71+D(j)*0.036
            let e=out(t,start,0.51)
            let send=23.37+D(j)*0.162
            let q=ease(t,send,send+0.54)
            let ping=ramp(t,send+0.39,send+1.03)
            if e>0 {
                line(0,0,x*e,y*e,3,0x7398e3,0.4)
                if q>0 {
                    line(0,0,x*q,y*q,5,0x6899ff,0.88)
                    if q<1 {disc(x*q,y*q,11,white)}
                }
                if ping>0 && ping<1 {circle(x,y,52+ping*47,0x98beff,4,1-ping)}
                let r=54*pop(t,start,0.54)*(1+0.09*sin(pi*ping))
                if r>0 {disc(x,y,r+5,ink);avatar(i,x,y,r)}
                if ping>0 {chatBadge(x+35,y+35,21*pop(ping,0.0,0.55))}
            }
        }
        let icon=78*max(k,0.001)
        disc(0,0,icon+14,0x16213d)
        bb(0,0,icon)
    }
}
func heart(_ x:D,_ y:D,_ r:D){
    layer(x,y,r/32) {
        g.move(to:p(0,27))
        g.addCurve(to:p(-31,-9),control1:p(-7,22),control2:p(-31,6))
        g.addCurve(to:p(0,-20),control1:p(-31,-29),control2:p(-10,-34))
        g.addCurve(to:p(31,-9),control1:p(10,-34),control2:p(31,-29))
        g.addCurve(to:p(0,27),control1:p(31,6),control2:p(7,22))
        g.setFillColor(rgb(0xff756f));g.fillPath()
    }
}
// The first three bubbles come from Mum. Her last line stays visible
// above the whole personal response as the chat scrolls.
struct ChatLine {
    let at:D, mine:Bool, words:[String], size:D, height:D, stamp:String
    let withHeart:Bool
    init(_ at:D, _ mine:Bool, _ lines:[String], _ size:D, _ h:D, _ stamp:String, heart:Bool=false) {
        self.at=at; self.mine=mine; words=lines; self.size=size
        height=h; self.stamp=stamp; withHeart=heart
    }
}
let conversation = [
    ChatLine(30.92,false,["Is this that FUD thing","you told us about?"],54,198,"2:17 AM"),
    ChatLine(32.98,false,["You did warn us it could","fall 50%."],54,198,"2:17 AM"),
    ChatLine(35.08,false,["I was actually worried about you."],50,134,"2:18 AM"),
    ChatLine(37.34,true,["I’m okay, Mum."],54,136,"2:18 AM",heart:true),
    ChatLine(38.65,true,["Honestly, I’m taking this","one seriously."],52,186,"2:18 AM"),
    ChatLine(40.62,true,["Give me a few hours. I’ll find out","what I can and call you."],50,186,"2:19 AM")
]
func mum(_ t:D) {
    bitmap(dark)
    let indicatorStart:D=30.05, first=conversation[0].at
    let gap:D=18
    let dots=out(t,indicatorStart,0.38)*(1-out(t,first,0.39))
    let sentBottom=435+announceHeight
    // Scroll only once the chat reaches the composer.
    var shift=113*dots-(893-sentBottom)
    for m in conversation {shift+=(m.height+gap)*out(t,m.at,0.39)}
    // Keep the prior line clear of the header between Mum’s second and third texts.
    shift+=26*(out(t,conversation[1].at,0.39)-out(t,conversation[2].at,0.39))
    // Keep a whole line of her opening text in view under her first reply.
    shift+=14*(out(t,first,0.39)-out(t,conversation[1].at,0.39))
    shift=max(0,shift)
    layer {
        g.clip(to:rect(0,184,1080,727))
        layer(0,-shift) {
            bubble(false,209,685,204,asks[0].components(separatedBy:"\n"),53,62,"2:13 AM")
            announcementBubble(435,"2:17 AM")
            if dots>0.01 {
                layer(54,sentBottom+16,0.85+0.15*dots,dots) {
                    box(0,0,175,97,48,0x2a3550)
                    for i in 0..<3 {
                        let v=0.5+0.5*sin((t-indicatorStart)*10-D(i)*1.8)
                        disc(51+D(i)*36,52-11*v,10,dim,0.4+0.6*v)
                    }
                }
            }
            var y=sentBottom+gap
            for m in conversation where t>=m.at {
                let textWidth=m.words.map{width($0,m.size,regular,-0.45)}.max()!
                let w=min(931,textWidth+84+(m.withHeart ? 73:0))
                let a=ease(t,m.at,m.at+0.22)
                layer(0,0,1,a) {
                    bubble(m.mine,y,w,m.height,m.words,m.size,59,m.stamp)
                    if m.withHeart {
                        heart(1026-77,y+58,27*pop(t,m.at+0.17,0.43))
                    }
                }
                y+=m.height+gap
            }
        }
    }
    header(true)
    composer()
}

func close(_ t:D) {
    bitmap(warm)
    let k=pop(t,33.26,0.6)
    bb(540,187,80*max(0.001,k))
    rise("Bitcoin Buddy",408,112,heavy,white,t,33.38,-3.7)
    rise("For the bitcoin friend.",527,74,serif,orange,t,33.52,-1.7)
    rise("DM @bitcoinbuddyhq to help test it.",675,48,med,white,t,33.97,-0.53)
    star(282,197,16,0.7+0.3*sin(t*3.1))
    star(865,273,13,0.7+0.3*sin(t*2.3))
    star(938,137,10,0.7+0.3*sin(t*3))
}

func draw(_ t:D) {
    if t<5.78 {notifications(t)}
    else if t<10.18 {card(t)}
    else if t<15.72 {intro(t)}
    else if t<25.74 {bot(t)}
    else if t<29.87 {fan(t-3)}
    else if t<43.74 {mum(t)}
    else {close(t-10.46)}
}
if CommandLine.arguments.count>1 {
    for arg in CommandLine.arguments.dropFirst() {
        autoreleasepool {
            draw(D(arg)!)
            let url=URL(fileURLWithPath:"frame-"+arg+".png")
            let dest=CGImageDestinationCreateWithURL(url as CFURL,"public.png" as CFString,1,nil)!
            CGImageDestinationAddImage(dest,g.makeImage()!,nil)
            _=CGImageDestinationFinalize(dest)
        }
    }
} else {
    for i in 0..<(fps*runtime) {
        autoreleasepool {
            draw(D(i)/D(fps))
            let data=Data(bytesNoCopy:g.data!,count:side*side*4,deallocator:.none)
            FileHandle.standardOutput.write(data)
        }
    }
}
