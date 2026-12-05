
/* ===== data2.js: cara pasang per tool + dua diagram =====
   TOOLS: hanya cara yang README sebut. Tool yang disebut tanpa langkah: tulis "README tidak menyebut".
   inst = [[label, perintah], ...]. mx = [perintah singkat, pembaruan, yang didapat] untuk tabel perbandingan. */
var TOOLS=[
{name:"{{TOOL_1_NAME}}",lvl:"{{TOOL_1_LEVEL}}",
 inst:[["{{LABEL_PASANG}}","{{PERINTAH PASANG DARI README}}"]],
 inv:"{{CARA MEMANGGIL SKILL DI TOOL INI}}",
 upd:"{{PERINTAH_PEMBARUAN_ATAU: README tidak menyebut perintah pembaruan.}}",
 note:"{{CATATAN DARI REPO}}",
 src:"README.md · {{BAGIAN}}",
 mx:["{{PERINTAH SINGKAT}}","{{PEMBARUAN_ATAU_tidak disebut README}}","{{YANG_DIDAPAT}}"]},
{name:"{{TOOL_2_NAME}}",lvl:"{{TOOL_2_LEVEL}}",
 inst:[["{{LABEL_PASANG}}","{{PERINTAH PASANG DARI README}}"]],
 inv:"{{CARA MEMANGGIL SKILL DI TOOL INI}}",
 upd:"{{README tidak menyebut perintah pembaruan.}}",
 note:"{{CATATAN DARI REPO}}",
 src:"README.md · {{BAGIAN}}",
 mx:["{{PERINTAH SINGKAT}}","{{tidak disebut README}}","{{YANG_DIDAPAT}}"]}
];

/* Diagram alur (#lifeSvg, viewBox 0 0 900 360). Simpul: id x y w h fill (pastel atau #ffffff) dash (opsional, 1 = putus-putus)
   t judul, s subjudul, d penjelasan (klik simpul), to = id simpul tujuan (panah). Baris bawah yang bukan urutan: beri caption. */
var LIFE_META={first:"{{LIFE_STEP_ID}}",caption:"{{CAPTION BARIS BUKAN URUTAN ATAU KOSONGKAN}}",captionY:204};
var LIFE=[
  {id:"{{LIFE_ENTRY_ID}}",x:16,y:8,w:240,h:44,fill:"#ffffff",dash:1,t:"{{JUDUL PINTU MASUK}}",s:"{{SUBJUDUL}}",d:"{{PENJELASAN}}",to:[]},
  {id:"{{LIFE_STEP_ID}}",x:16,y:68,w:200,h:70,fill:"#FFE8A3",t:"{{LANGKAH_1}}",s:"{{SKILL}}",d:"{{PENJELASAN}}",to:["{{LIFE_STEP2_ID}}"]},
  {id:"{{LIFE_STEP2_ID}}",x:260,y:68,w:200,h:70,fill:"#BCDCF7",t:"{{LANGKAH_2}}",s:"{{SKILL}}",d:"{{PENJELASAN}}",to:["{{LIFE_STEP3_ID}}"]},
  {id:"{{LIFE_STEP3_ID}}",x:504,y:68,w:200,h:70,fill:"#C3EBD2",t:"{{LANGKAH_3}}",s:"{{SKILL}}",d:"{{PENJELASAN}}",to:[]}
];

/* Diagram cara dipanggil / dimuat (#shipSvg, viewBox -8 -8 916 256). Panah selalu ke kanan (x tujuan > x asal). */
var SHIP_META={first:"{{SHIP_FIRST_ID}}"};
var SHIPG=[
  {id:"{{SHIP_FIRST_ID}}",x:16,y:80,w:170,h:70,fill:"#FFE8A3",t:"{{JUDUL}}",s:"{{SUBJUDUL}}",d:"{{PENJELASAN}}",to:["{{SHIP_B_ID}}"]},
  {id:"{{SHIP_B_ID}}",x:260,y:16,w:200,h:70,fill:"#BCDCF7",t:"{{JUDUL}}",s:"{{SUBJUDUL}}",d:"{{PENJELASAN}}",to:[]},
  {id:"{{SHIP_C_ID}}",x:260,y:144,w:200,h:70,fill:"#DCD1F6",t:"{{JUDUL}}",s:"{{SUBJUDUL}}",d:"{{PENJELASAN}}",to:[]}
];
