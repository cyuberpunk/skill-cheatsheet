<script>
"use strict";
/* ===== data1.js: kategori + semua skill =====
   Ganti SEMUA {{PLACEHOLDER}}. Isi halaman wajib Bahasa Indonesia.
   Kategori: pakai grup milik repo; pecah atau gabung sampai tepat lima, lalu jelaskan di halaman.
   id kategori tetap d b v r s (slot warna di CSS). mk = nomor mark.mN untuk highlight di kartu. */
var CATS=[
  {id:"d",name:"{{CAT_D_NAME}}",mk:"1"},
  {id:"b",name:"{{CAT_B_NAME}}",mk:"2"},
  {id:"v",name:"{{CAT_V_NAME}}",mk:"3"},
  {id:"r",name:"{{CAT_R_NAME}}",mk:"4"},
  {id:"s",name:"{{CAT_S_NAME}}",mk:"5"}
];
var CAT={}; CATS.forEach(function(c){CAT[c.id]=c;});

/* Cara dipicu. Kunci = nilai s.inv. c = kelas CSS (invu kuning, invm biru).
   Tambah kunci lain jika repo punya (mis. boot). t = teks lencana. */
var INV={
  user:{t:"{{INV USER LABEL}}",c:"invu"},
  model:{t:"{{INV MODEL LABEL}}",c:"invm"}
};
/* awalan panggil, mis. "/nama:" untuk plugin Claude, atau "" bila tidak ada */
var CALL_PREFIX="{{CALL_PREFIX}}";
/* catatan di bawah urutan di Pemilih (boleh markup md) */
var PICKER_NOTE="{{PICKER_NOTE}}";

/* n nama folder skill, c kategori, g sub-tag, inv kunci INV, d ringkas, t kapan, cmd cara panggil,
   i contoh input, o contoh output (ilustrasi, array baris), s lihat juga (nama harus ada di SK), x catatan.
   Markup di dalam string: **tebal**  `kode`  __garis bawah__  ==sorot==
   SK.length harus sama dengan jumlah folder skill di repo (verify --cards). Contoh di bawah hanya cetakan. */
var SK=[
{n:"{{SKILL_1}}",c:"d",g:"{{SUBTAG}}",inv:"user",
 cmd:"{{CARA PANGGIL DARI README}}",
 d:"{{RINGKAS 1 KALIMAT}} **{{HAL_PENTING}}**.",
 t:"{{KAPAN DIPAKAI}}",
 i:"{{CONTOH INPUT NYATA}}",
 o:["{{BARIS OUTPUT 1}}","{{BARIS OUTPUT 2}}"],
 s:["{{SKILL_2}}"],
 x:"{{CATATAN DARI REPO ATAU KOSONG}}"},
{n:"{{SKILL_2}}",c:"b",g:"{{SUBTAG}}",inv:"model",
 cmd:"{{CARA PANGGIL DARI README}}",
 d:"{{RINGKAS 1 KALIMAT}}",
 t:"{{KAPAN DIPAKAI}}",
 i:"{{CONTOH INPUT NYATA}}",
 o:["{{BARIS OUTPUT 1}}"],
 s:["{{SKILL_1}}"],
 x:""},
{n:"{{SKILL_3}}",c:"v",g:"{{SUBTAG}}",inv:"model",cmd:"{{CARA PANGGIL DARI README}}",d:"{{RINGKAS 1 KALIMAT}}",t:"{{KAPAN DIPAKAI}}",i:"{{CONTOH INPUT NYATA}}",o:["{{BARIS OUTPUT 1}}"],s:[],x:""},
{n:"{{SKILL_4}}",c:"r",g:"{{SUBTAG}}",inv:"model",cmd:"{{CARA PANGGIL DARI README}}",d:"{{RINGKAS 1 KALIMAT}}",t:"{{KAPAN DIPAKAI}}",i:"{{CONTOH INPUT NYATA}}",o:["{{BARIS OUTPUT 1}}"],s:[],x:""},
{n:"{{SKILL_5}}",c:"s",g:"{{SUBTAG}}",inv:"model",cmd:"{{CARA PANGGIL DARI README}}",d:"{{RINGKAS 1 KALIMAT}}",t:"{{KAPAN DIPAKAI}}",i:"{{CONTOH INPUT NYATA}}",o:["{{BARIS OUTPUT 1}}"],s:[],x:""}
];
