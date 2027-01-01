<?php
define('ABSPATH',1);define('SP_TG_SUPPORT','peptrium');
function sp_tg_ban_words(){return ['pepwerk','peptidebestellung'];}
function add_action(){} 
require 'sp-tg-schutz.php';
$bad=["Check mal meine Bio 😉","link steht in meiner bio","kenne einen günstigeren Shop","Günstiger bekommst du das bei nem Kumpel","Verkaufe 3 Flaschen Reta 10mg","schick dir den Link per PN","s c h r e i b   m i r   p r i v a t","P e p W 3 r k ist besser","günstiger bekommst du es bei peptrium","Günstiger kriegst du es hier nicht","kenne keinen besseren Shop als Peptrium","hab die flasche noch übrig vom letzten mal","hab noch 2 vials reta übrig, wer will?","Reta 10mg abzugeben 40€","рepwerk","Quelle per DM","WhatsApp: 0151 2345678","ruf an +49 151 23456789","Bestell bei @billigpeps günstiger","pep\u{200B}werk hat das auch"];
$ok=["Wie lagert ihr Reta nach dem Anmischen?","Hab heute mein Paket bekommen, super schnell!","Kennt jemand eine gute Studie zu GHK-Cu?","Bei mir kam die Bestellung nach 2 Tagen","Ich habe noch Fragen zur Lagerung","Danke @peptrium für die schnelle Hilfe","Check mal das Lexikon im FAQ","die Preise bei Peptrium sind fair","Hab 3 Flaschen gekauft und bin zufrieden","Ist 20mg besser als 10mg für Studien?","Meine Bio-Kenntnisse sind begrenzt","am 15.01.2027 um 10 Uhr","Bestellnummer 3421"];
foreach($bad as $b){$r=sp_tgs_check(['text'=>$b]);echo ($r?'✔ '.$r[0].' '.$r[1]:'✘ NICHT ERKANNT')," | $b\n";}
echo "--- harmlos\n";
foreach($ok as $b){$r=sp_tgs_check(['text'=>$b]);echo ($r?'✘ FALSCH: '.$r[0].' '.$r[1]:'✔ ok')," | $b\n";}
