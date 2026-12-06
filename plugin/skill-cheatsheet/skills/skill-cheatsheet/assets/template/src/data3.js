
/* ===== data3.js: task picker, scenarios, cheat table =====
   Every steps[].n and SCN steps[].sk MUST be a real skill name in SK. */
var TASKS=[
{id:"{{TASK_1_ID}}",l:"{{SITUATION 1, finishing the sentence I am ...}}",
 p:"{{EXAMPLE PROMPT IN THE USER'S LANGUAGE}}",
 steps:[
  {n:"{{SKILL_1}}",w:"{{REASON FOR STEP 1}}"},
  {n:"{{SKILL_2}}",w:"{{REASON FOR STEP 2}}"}
 ]},
{id:"{{TASK_2_ID}}",l:"{{SITUATION_2}}",
 p:"{{EXAMPLE PROMPT}}",
 steps:[
  {n:"{{SKILL_3}}",w:"{{REASON}}"}
 ]}
];

/* SCN: t title, out = sketch of the final output (illustrative). Step: n label, sk skill name, a short note,
   p copyable prompt, d explanation, o expected output (illustrative). */
var SCN=[
{t:"{{SCENARIO 1 TITLE}}",
 out:"{{FINAL OUTPUT SKETCH}}",
 steps:[
  {n:"{{SKILL_1}}",sk:"{{SKILL_1}}",a:"{{NOTE}}",p:"{{PROMPT}}",d:"{{EXPLANATION}}",o:"{{ILLUSTRATIVE OUTPUT}}"},
  {n:"{{SKILL_2}}",sk:"{{SKILL_2}}",a:"{{NOTE}}",p:"{{PROMPT}}",d:"{{EXPLANATION}}",o:"{{ILLUSTRATIVE OUTPUT}}"}
 ]}
];

/* CHEAT: [category, need, command/skill, result]. One row per skill is recommended, same order as SK. */
var CHEAT=[
["d","{{NEED}}","{{CALL_PREFIX}}{{SKILL_1}}","{{RESULT}}"],
["b","{{NEED}}","{{CALL_PREFIX}}{{SKILL_2}}","{{RESULT}}"],
["v","{{NEED}}","{{CALL_PREFIX}}{{SKILL_3}}","{{RESULT}}"],
["r","{{NEED}}","{{CALL_PREFIX}}{{SKILL_4}}","{{RESULT}}"],
["s","{{NEED}}","{{CALL_PREFIX}}{{SKILL_5}}","{{RESULT}}"]
];

/* OPTS / EDGES: used in single-skill mode (page section) and per-card in multi-skill. Each item has src. */
var OPTS=[];
var EDGES=[];
