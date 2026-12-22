// Original music and foley. 48 kHz f32le stereo.
import Foundation
typealias D = Double
let hz=48000, count=48*hz, tau=D.pi*2
var l=[D](repeating:0,count:count),r=l, seed:UInt64=9821834
func random()->D{
    seed=seed &* 6364136223846793005 &+ 1442695040888963407
    return D(seed >> 32)/2147483648 - 1
}
func write(_ start:D,_ duration:D,_ amp:D,_ pan:D=0,_ wave:(D)->D) {
    let index=Int(start*D(hz))
    let reach=min(count-index,Int(duration*D(hz)))
    let al=amp*sqrt(1-pan),ar=amp*sqrt(1+pan)
    for j in 0..<reach {
        let t=D(j)/D(hz)
        let v=wave(t)*min(1.0,D(reach-j)/340.0)
        l[index+j]+=al*v;r[index+j]+=ar*v
    }
}
func note(_ m:Int)->D {440*pow(2,D(m-69)/12)}
func envelope(_ t:D,_ attack:D,_ release:D)->D {min(1,t/attack)*exp(-t/release)}
func ping(_ start:D,_ freq:D,_ vol:D,_ pan:D=0) {
    for (delay,mul) in [(0.0,0.82),(0.087,1.23)] {
        write(start+delay,0.78,vol,pan){t in
            let y=t*tau*freq*mul+0.39*(1-exp(-t*86))
            let tone=sin(y)+0.21*sin(2.01*y)*exp(-t*28)+0.08*sin(3.1*y)
            return envelope(t,0.004,delay==0 ? 0.062:0.146)*tone
        }
    }
}
func buzz(_ start:D,_ vol:D) {
    write(start,0.31,vol){t in
        let phase=tau*(125*t+24*t*t)
        return min(1,t*64)*exp(-10*t)*(sin(phase)+0.48*sin(phase*2.03)+0.24*random())
    }
}
func key(_ start:D,_ vol:D,_ pitch:D){
    write(start,0.053,vol,0.12*random()){t in
        let x=t*tau*pitch
        return envelope(t,0.0014,0.0085)*(sin(x)+0.56*sin(2.75*x)+0.54*random())
    }
}
func felt(_ start:D,_ m:Int,_ vol:D,_ pan:D=0,_ len:D=3.6) {
    let f=note(m)
    write(start,len,vol,pan){t in
        let x=t*tau*f
        let h=0.36*sin(2.0009*x)*exp(-3*t)+0.16*sin(3.005*x)*exp(-5.8*t)+0.09*sin(4.009*x)*exp(-9*t)
        let u=0.7*sin(x)+0.29*sin(x*0.9983)+h+0.03*random()*exp(-90*t)
        return u*envelope(t,0.009,0.98)*min(1,(len-t)*2.7)
    }
}
func pad(_ start:D,_ notes:[Int],_ volume:D,_ length:D){
    for (j,m) in notes.enumerated() {
        let f=note(m)
        let pan = j%2==0 ? -0.34:0.34
        write(start,length,volume,pan){t in
            let u=t*tau*f
            let x=sin(u+0.2*sin(t*4.2))+0.6*sin(u*1.003)+0.3*sin(u*1.996)
            return x*pow(max(0,sin(t*D.pi/length)),1.6)
        }
    }
}
func wind(_ start:D,_ length:D,_ level:D) {
    var lo:D=0,mid:D=0
    write(start,length,level){t in
        let f=t/length
        lo+=0.033*(random()-lo);mid+=0.018*(lo-mid)
        return (lo-mid)*pow(sin(f*D.pi),3)
    }
}
func tap(_ st:D,_ vol:D){
    write(st,0.74,vol){t in
        let phase=tau*(68*t+1.1*(1-exp(-t*78)))
        return envelope(t,0.004,0.161)*(sin(phase)+0.42*sin(phase*2.0))
    }
}
// Phone on a bedside table. The pings become the rhythm.
let arrivals=[0.08,2.44,3.26,3.89,4.27,4.57,4.81,5.02,5.18,5.32,5.44,5.55]
pad(0,[38,45,53],0.027,5.9)
for (i,t) in arrivals.enumerated(){
    let f=[783.99,698.46,659.26,587.33][i%4]
    if i<4 {buzz(t,0.104)}
    ping(t+0.032,f,i<3 ? 0.155:0.097,D(i%3-1)*0.19)
}
wind(4.75,1.067,0.44)
for i in Int(5.66*48000)..<Int(5.786*48000) {
    let x=max(0.0,1-(D(i)/48000.0-5.66)/0.07); l[i]*=x;r[i]*=x
}
tap(5.79,0.24)
felt(5.81,38,0.141);felt(5.86,57,0.093,-0.25);felt(5.94,65,0.096,0.25)
felt(7.74,64,0.144,0.17)
pad(6.95,[38,53,57,64],0.024,4.03)
wind(9.72,0.79,0.21)
let sections:[(D,[Int])]=[(10.18,[34,53,57,62]),(12.38,[41,57,60,64]),(14.58,[36,55,62,64]),(16.78,[38,53,57,65]),(18.98,[34,53,57,62]),(21.18,[36,55,60,64]),(23.38,[36,55,62,64])]
for (i,unit) in sections.enumerated(){
    let (t,n)=unit
    pad(t-0.19,n,0.021,3.21)
    felt(t,n[0],0.126)
    for j in 1...3 {felt(t+0.027*D(j),n[j],0.056,0.29*D(j-2),2.9)}
    if i<3 {
        felt(t+0.825,n[3]+7,0.055,0.25,1.8)
        felt(t+1.37,n[1]+12,0.076,-0.2,1.9)
    }
    tap(t,0.132)
}
// Short phrases leave space between the sentences of the announcement.
for (start,end) in [(16.08,16.88),(17.20,18.50),(19.74,21.04)] {
    for time in stride(from:start,to:end,by:0.055) {
        key(time+random()*0.009,0.026+0.015*random(),380+91*random())
    }
}
for t in [21.83,22.72,23.12,25.07] {key(t,0.077,405);tap(t,0.079)}
wind(25.0,1.1,0.24)
felt(25.77,41,0.18);pad(25.43,[41,48,57,64],0.04,4.64)
for (i,m) in [53,60,65,69,72,69,65,60,67,69,72,77].enumerated(){
    let t=26.76+D(i)*0.162
    felt(t,m,0.074,0.63*sin(D(i)*tau/12),1.91)
}
// Wait for Mum. Let the last incoming message ring in the silence.
for j in 0..<3 {key(30.12+D(j)*0.19,0.017,360)}
ping(30.94,587.33,0.096,-0.1)
pad(31.02,[38,53,57,64],0.021,3.62)
felt(31.42,62,0.089,-0.18,2.72)
ping(33.00,587.33,0.079,-0.1)
felt(33.41,57,0.08,0.12,1.44)
ping(35.10,659.26,0.111)
felt(35.68,46,0.129);felt(35.71,65,0.119,-0.23);felt(35.76,69,0.092,0.19)
pad(35.42,[34,53,57,62],0.031,4.84)
felt(36.62,64,0.07);felt(37.27,60,0.084)
// A soft double beat under the heart, then an answer in three parts.
tap(37.52,0.129);tap(37.74,0.092)
for t in [37.34,38.65,40.62] {key(t,0.054,430)}
felt(38.29,67,0.061,0.28)
pad(38.40,[38,53,57,65],0.024,3.21)
felt(38.71,50,0.101);felt(38.78,65,0.068,-0.17)
pad(40.46,[36,55,60,64],0.025,3.49)
felt(40.72,48,0.115);felt(40.77,64,0.083,0.17);felt(42.07,67,0.071,-0.16)
pad(43.31,[41,48,57,64,67],0.027,4.57)
for (i,m) in [41,53,57,60,65,69].enumerated(){
    felt(43.78+0.066*D(i),m,0.115-0.007*D(i),D(i-2)*0.12,4.1)
}
felt(45.05,72,0.078,0.26);felt(45.94,69,0.053,-0.21);felt(45.98,65,0.072,0.21)
// Discrete reflections
for (n,a) in [(0.071,0.087),(0.149,0.067),(0.252,0.046),(0.337,0.026)] {
    let d=Int(n*48000)
    for i in d..<count {
        l[i]+=r[i-d]*a;r[i]+=l[i-d]*a*0.93
    }
}
var result=[Float](); result.reserveCapacity(count*2)
for i in 0..<count {
    let last=min(1.0,D(count-i)/51500)
    result.append(Float(tanh(1.6*l[i])*last));result.append(Float(tanh(1.6*r[i])*last))
}
result.withUnsafeBytes {FileHandle.standardOutput.write(Data($0))}
