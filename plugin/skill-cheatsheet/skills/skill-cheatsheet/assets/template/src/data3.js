
/* ===== data3.js: pemilih tugas, skenario, tabel cheat =====
   Setiap steps[].n dan SCN steps[].sk HARUS nama skill nyata di SK. */
var TASKS=[
{id:"{{TASK_1_ID}}",l:"{{SITUASI 1 DIAWALI Aku sedang}}",
 p:"{{PROMPT CONTOH DALAM BAHASA PENGGUNA}}",
 steps:[
  {n:"{{SKILL_1}}",w:"{{ALASAN LANGKAH 1}}"},
  {n:"{{SKILL_2}}",w:"{{ALASAN LANGKAH 2}}"}
 ]},
{id:"{{TASK_2_ID}}",l:"{{SITUASI_2}}",
 p:"{{PROMPT CONTOH}}",
 steps:[
  {n:"{{SKILL_3}}",w:"{{ALASAN}}"}
 ]}
];

/* SCN: t judul, out = sketsa output akhir (ilustrasi). Langkah: n label, sk nama skill, a keterangan singkat,
   p prompt yang bisa disalin, d penjelasan, o output yang diharapkan (ilustrasi). */
var SCN=[
{t:"{{JUDUL SKENARIO 1}}",
 out:"{{SKETSA OUTPUT AKHIR}}",
 steps:[
  {n:"{{SKILL_1}}",sk:"{{SKILL_1}}",a:"{{KETERANGAN}}",p:"{{PROMPT}}",d:"{{PENJELASAN}}",o:"{{OUTPUT ILUSTRASI}}"},
  {n:"{{SKILL_2}}",sk:"{{SKILL_2}}",a:"{{KETERANGAN}}",p:"{{PROMPT}}",d:"{{PENJELASAN}}",o:"{{OUTPUT ILUSTRASI}}"}
 ]}
];

/* CHEAT: [kategori, kebutuhan, perintah/skill, hasil]. Satu baris per skill disarankan, urutan sama dengan SK. */
var CHEAT=[
["d","{{KEBUTUHAN}}","{{CALL_PREFIX}}{{SKILL_1}}","{{HASIL}}"],
["b","{{KEBUTUHAN}}","{{CALL_PREFIX}}{{SKILL_2}}","{{HASIL}}"],
["v","{{KEBUTUHAN}}","{{CALL_PREFIX}}{{SKILL_3}}","{{HASIL}}"],
["r","{{KEBUTUHAN}}","{{CALL_PREFIX}}{{SKILL_4}}","{{HASIL}}"],
["s","{{KEBUTUHAN}}","{{CALL_PREFIX}}{{SKILL_5}}","{{HASIL}}"]
];
