<script>
"use strict";
/* ===== data1.js: categories + all skills =====
   Replace EVERY {{PLACEHOLDER}}. All page copy is in the chosen language (see locale.json _lang).
   Categories: use the repo's own groups; split or merge to exactly five, then explain it on the page.
   Category ids stay d b v r s (color slots in the CSS). mk = the mark.mN number for highlights on cards. */
var CATS=[
  {id:"d",name:"{{CAT_D_NAME}}",mk:"1"},
  {id:"b",name:"{{CAT_B_NAME}}",mk:"2"},
  {id:"v",name:"{{CAT_V_NAME}}",mk:"3"},
  {id:"r",name:"{{CAT_R_NAME}}",mk:"4"},
  {id:"s",name:"{{CAT_S_NAME}}",mk:"5"}
];
var CAT={}; CATS.forEach(function(c){CAT[c.id]=c;});

/* How a skill is triggered. Key = the s.inv value. c = CSS class (invu yellow, invm blue).
   Add other keys if the repo has them (e.g. boot). t = badge text. */
var INV={
  user:{t:"{{INV USER LABEL}}",c:"invu"},
  model:{t:"{{INV MODEL LABEL}}",c:"invm"}
};
/* call prefix, e.g. "/name:" for a Claude plugin, or "" if none */
var MODE="multi-skill"; /* single-skill when the census finds exactly one skill */
var CALL_PREFIX="{{CALL_PREFIX}}";
/* note under the order in the Picker (md markup allowed) */
var PICKER_NOTE="{{PICKER_NOTE}}";

/* n skill folder name, c category, g sub-tag, inv INV key, d summary, t when to use, cmd how to call,
   i example input, o example output (illustrative, array of lines), s see also (names must exist in SK), x note.
   Markup inside strings: **bold**  `code`  __underline__  ==highlight==
   SK.length must equal the number of skill folders in the repo (verify --cards). The rows below are only a mold. */
var SK=[
{n:"{{SKILL_1}}",c:"d",g:"{{SUBTAG}}",inv:"user",
 cmd:"{{HOW TO CALL, FROM README}}",
 d:"{{ONE-SENTENCE SUMMARY}} **{{KEY POINT}}**.",
 t:"{{WHEN TO USE}}",
 i:"{{REAL EXAMPLE INPUT}}",
 o:["{{OUTPUT LINE 1}}","{{OUTPUT LINE 2}}"],
 s:["{{SKILL_2}}"],
 x:"{{NOTE FROM REPO OR EMPTY}}"},
{n:"{{SKILL_2}}",c:"b",g:"{{SUBTAG}}",inv:"model",
 cmd:"{{HOW TO CALL, FROM README}}",
 d:"{{ONE-SENTENCE SUMMARY}}",
 t:"{{WHEN TO USE}}",
 i:"{{REAL EXAMPLE INPUT}}",
 o:["{{OUTPUT LINE 1}}"],
 s:["{{SKILL_1}}"],
 x:""},
{n:"{{SKILL_3}}",c:"v",g:"{{SUBTAG}}",inv:"model",cmd:"{{HOW TO CALL, FROM README}}",d:"{{ONE-SENTENCE SUMMARY}}",t:"{{WHEN TO USE}}",i:"{{REAL EXAMPLE INPUT}}",o:["{{OUTPUT LINE 1}}"],s:[],x:""},
{n:"{{SKILL_4}}",c:"r",g:"{{SUBTAG}}",inv:"model",cmd:"{{HOW TO CALL, FROM README}}",d:"{{ONE-SENTENCE SUMMARY}}",t:"{{WHEN TO USE}}",i:"{{REAL EXAMPLE INPUT}}",o:["{{OUTPUT LINE 1}}"],s:[],x:""},
{n:"{{SKILL_5}}",c:"s",g:"{{SUBTAG}}",inv:"model",cmd:"{{HOW TO CALL, FROM README}}",d:"{{ONE-SENTENCE SUMMARY}}",t:"{{WHEN TO USE}}",i:"{{REAL EXAMPLE INPUT}}",o:["{{OUTPUT LINE 1}}"],s:[],x:""}
];
