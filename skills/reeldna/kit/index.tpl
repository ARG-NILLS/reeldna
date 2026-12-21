<!doctype html>
<html lang="@LANG@"><head><meta charset="utf-8"><title>@TITLE@</title>
<style>
@font-face{font-family:Grotesk;src:url('assets/display.ttf');font-weight:700}
@font-face{font-family:Mono;src:url('assets/mono.ttf')}
*{margin:0;box-sizing:border-box}
body,#main{width:1080px;height:1920px;overflow:hidden;background:var(--paper);color:var(--ink)}
:root{--paper:@PAPER@;--ink:@INK@;--spot:@SPOT@;--violet:@VIOLET@}
#main{position:relative;font-family:Mono,monospace}
#main:before{content:"";position:absolute;inset:0;opacity:.08;background:radial-gradient(var(--ink) 1.6px,transparent 1.9px) 0 0/36px 36px}
#main:after{content:"";position:absolute;inset:70px 78px;border:1px solid currentColor;opacity:.18;pointer-events:none}
.top,.bottom{display:flex;align-items:center;justify-content:space-between;position:absolute;left:133px;width:795px;font-size:29px;letter-spacing:2px}
.top{top:292px}.bottom{bottom:391px;letter-spacing:1px}
.brand{font:700 47px Grotesk;letter-spacing:-2px}
.brand span,.num{color:var(--spot)}
#line{position:absolute;top:354px;left:135px;width:794px;height:5px;background:var(--spot);transform-origin:left}
#art{position:absolute;inset:0;width:1080px;height:1920px}
#title{position:absolute;top:387px;left:129px;width:820px;font:700 120px/.96 Grotesk;letter-spacing:-5px;white-space:pre-line}
#title span{color:var(--spot)}
#fit{position:absolute;top:565px;left:120px;width:820px;height:760px}
#caption{position:absolute;left:125px;width:830px;top:1340px;text-align:center;font:700 49px/1.16 Grotesk;letter-spacing:-1.6px}
#stage{position:absolute;top:308px;left:135px;font-size:27px}
</style>
<script src="assets/gsap.min.js"></script>
</head><body>
<main id="main" data-composition-id="main" data-duration="15" data-fps="30" data-width="1080" data-height="1920" data-start="0">
<div id="scene" class="clip" data-start="0" data-duration="15" data-track-index="1">
<div class="top"><b class="brand">Reel<span>DNA</span></b><span>@SERIES@</span></div>
<div id="line"></div>
<div id="title">@TITLE@</div>
<svg id="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
<defs>
<pattern id="hatch" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V16" stroke="var(--ink)" stroke-width="3" opacity=".35"/></pattern>
<g id="pin"><path d="M-20 0H20M0 -20V20" stroke="currentColor" stroke-width="2"/></g>
<g id="hex"><path d="M-155 0L-77.5 -134.23H77.5L155 0L77.5 134.23H-77.5Z" fill="currentColor" stroke="var(--ink)" stroke-width="4"/></g>
<g id="nut"><use href="#hex"/><circle r="48" fill="var(--paper)" stroke="var(--ink)" stroke-width="5"/><circle r="96" fill="none" stroke="var(--ink)" stroke-opacity=".42" stroke-width="3"/></g>
</defs>
<g transform="translate(540 1005)" stroke="currentColor" fill="none" opacity=".24">
<circle r="346" stroke-dasharray="8 14" stroke-width="2"/><path d="M-439 0H439M0 -345V345" stroke-width="2"/>
<use href="#pin" x="-397" y="-323"/><use href="#pin" x="397" y="-323"/><use href="#pin" x="397" y="323"/><use href="#pin" x="-397" y="323"/>
</g>
<g id="graphics" transform="translate(540 1005)">
<g id="choice">
<g id="disc" transform="translate(-205 0)"><circle cy="27" r="152" fill="var(--ink)"/><circle r="152" stroke="var(--ink)" stroke-width="5" fill="var(--violet)"/><circle r="48" fill="var(--paper)" stroke="var(--ink)" stroke-width="4"/><circle r="96" stroke="var(--ink)" stroke-width="3" opacity=".5" fill="none"/></g>
<g id="key"><use href="#hex" y="28"/><use href="#nut" color="var(--spot)"/></g>
<g text-anchor="middle" font-size="52" fill="currentColor"><text x="-205" y="218">A</text><text x="205" y="218">B</text></g>
<g id="target"><path d="M-155 0L-77.5 -134.23H77.5L155 0L77.5 134.23H-77.5Z" stroke="currentColor" stroke-width="9" stroke-dasharray="20 12" fill="none"/></g>
</g>
<g id="diagram">@DIAGRAM@</g>
<g id="flat"><rect x="-294" y="-220" width="588" height="460" rx="32" fill="url(#hatch)" stroke="var(--ink)" stroke-width="5"/><use href="#hex" color="var(--paper)"/><g id="insert"><use href="#nut" color="var(--spot)"/></g></g>
<g id="field">@GRID@</g>
<g id="done"><use href="#hex"/><use href="#nut" color="var(--spot)" transform="translate(0 -12)"/><circle r="50" cy="-12" fill="var(--ink)"/><path id="check" d="M-24 -12l16 17 33 -38" stroke="var(--paper)" stroke-width="9" fill="none" stroke-linecap="round"/></g>
</g>
</svg>
@CANVAS@
<div id="caption"></div><div class="bottom"><span id="section"></span><span class="num" id="num"></span></div>
</div>
<audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="15" data-track-index="2" data-volume="1"></audio>
</main>
<script>window.reelCopy=@DATA@;</script>
@LIB@
<script src="assets/scene.js"></script></body></html>
