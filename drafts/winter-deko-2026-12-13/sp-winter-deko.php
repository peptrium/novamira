<?php
/**
 * Plugin Name: SP Winter-Deko
 * Dezenter Schneefall + Schnee-Kanten an dunklen Bereichen (12.12.2026 – 6.1.2027).
 * Nicht auf Kasse, Danke-Seite, Konto. Aus: Option sp_wkd_off = 1. Bei "Bewegung reduzieren" kein Schneefall.
 */
if (!defined('ABSPATH')) { exit; }

function sp_wkd_on() {
    if (get_option('sp_wkd_off')) return false;
    $now = time();
    if ($now < 1797030000 || $now > 1799276399) return false; // 12.12.2026 0:00 – 6.1.2027 23:59 Berlin (ungefähr)
    if (is_admin() || wp_doing_ajax()) return false;
    if (function_exists('is_checkout') && (is_checkout() || is_account_page())) return false;
    return true;
}

add_action('wp_head', function () {
    if (!sp_wkd_on()) return;
    ?>
<style id="sp-wkd-css">
#sp-snow{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:40}
body.sp-cd-on #sp-snow,body.sp-gate-locked #sp-snow{display:none}
#sp-cat .hero{position:relative}
#sp-cat .hero::after,.sp-wkd-drift::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:16px;pointer-events:none;
background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 16' preserveAspectRatio='none'%3E%3Cpath d='M0 16V9c18-5 30 3 48 0s28-7 48-4 28 6 50 3 30-8 52-5 30 7 50 4 30-6 50-4 30 6 52 3 30-5 50-3v13z' fill='%23F4F6F9'/%3E%3C/svg%3E") bottom/100% 100% no-repeat}
#sp-cat .hero::before{content:"";position:absolute;right:14px;top:14px;width:86px;height:86px;opacity:.13;pointer-events:none;
background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='1.2' stroke-linecap='round'%3E%3Cpath d='M12 2v20M3.3 7l17.4 10M3.3 17L20.7 7M12 5l-2-2M12 5l2-2M12 19l-2 2M12 19l2 2M5.6 8.2l-2.7.4M5.6 8.2l-.9-2.6M18.4 15.8l2.7-.4M18.4 15.8l.9 2.6M5.6 15.8l-2.7-.4M5.6 15.8l-.9 2.6M18.4 8.2l2.7.4M18.4 8.2l.9-2.6'/%3E%3C/svg%3E") center/contain no-repeat}
@media (min-width:768px){body:not(.home) #sp-top-banner{box-shadow:0 20px 0 0 #121417}}
@media (min-width:1024px){#sp-cat .hero::before{width:140px;height:140px;right:40px;top:26px}}
</style>
    <?php
}, 60);

add_action('wp_footer', function () {
    if (!sp_wkd_on()) return;
    ?>
<canvas id="sp-snow" aria-hidden="true"></canvas>
<script id="sp-wkd-js">
(function(){
if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){var c0=document.getElementById('sp-snow');if(c0)c0.remove();return;}
var c=document.getElementById('sp-snow');if(!c)return;var x=c.getContext('2d'),W,H,D,F=[],run=true;
function mk(y){var r=Math.random();return{x:Math.random()*W,y:y==null?Math.random()*H:y,r:1+r*1.8,s:.25+r*.55,d:Math.random()*6.28,a:.45+Math.random()*.5};}
function rs(){D=Math.min(2,window.devicePixelRatio||1);W=innerWidth;H=innerHeight;c.width=W*D;c.height=H*D;x.setTransform(D,0,0,D,0,0);
var n=Math.round(Math.min(44,Math.max(18,W/16)));while(F.length<n)F.push(mk());F.length=n;}
rs();addEventListener('resize',rs);
document.addEventListener('visibilitychange',function(){run=!document.hidden;if(run)requestAnimationFrame(t);});
function t(){if(!run)return;x.clearRect(0,0,W,H);
for(var i=0;i<F.length;i++){var f=F[i];f.y+=f.s;f.d+=.012;f.x+=Math.sin(f.d)*.35;
if(f.y>H+4){F[i]=mk(-4);continue;}if(f.x>W+4)f.x=-4;if(f.x<-4)f.x=W+4;
x.beginPath();x.arc(f.x,f.y,f.r,0,6.283);x.fillStyle='rgba(255,255,255,'+f.a+')';x.fill();}
requestAnimationFrame(t);}
requestAnimationFrame(t);
})();
</script>
    <?php
}, 50);
