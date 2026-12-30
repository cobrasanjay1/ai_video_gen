// Reuse the articulated scene's action timeline. Direct lens and light per beat.
function draw(seconds){
 const {beats,style,metrics}=storyboard
 const shot=beats.find(v=>seconds<v.end)||beats.at(-1)
 const u=clamp((seconds-shot.start)/(shot.end-shot.start))
 const pace={measured:.55,flowing:.85,dramatic:1.15}[style.motion]
 const amp=pace*(.75+Math.min(1,metrics.median_frame_change/18))
 const scale=seconds>36?1:1+amp*({wide:0,close:.066,track:.034}[shot.shot]+.012*sin(PI*u))
 const pan=shot.shot==='track'?(u-.5)*12:0
 c.save()
 c.translate(640+pan,320)
 c.scale(scale,scale)
 c.translate(-640,-320)
 drawCourt(seconds)
 c.restore()
 c.save()
 c.globalCompositeOperation='soft-light'
 c.globalAlpha=.21
 c.fillStyle={ember:'#ef6129',dusk:'#9077c9',tide:'#3989be',gold:'#ffc44f',forest:'#579a77'}[style.palette]
 c.fillRect(0,0,1280,720)
 c.restore()
}
