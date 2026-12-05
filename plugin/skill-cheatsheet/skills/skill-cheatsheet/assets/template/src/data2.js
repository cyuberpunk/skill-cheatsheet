
/* ===== data2.js: install methods per tool + two diagrams =====
   TOOLS: only the ways the README gives. A tool named without steps: write "README does not mention it".
   inst = [[label, command], ...]. mx = [short command, update, what you get] for the comparison table. */
var TOOLS=[
{name:"{{TOOL_1_NAME}}",lvl:"{{TOOL_1_LEVEL}}",
 inst:[["{{INSTALL_LABEL}}","{{INSTALL COMMAND FROM README}}"]],
 inv:"{{HOW TO CALL SKILLS IN THIS TOOL}}",
 upd:"{{UPDATE_COMMAND_OR: README does not mention an update command.}}",
 note:"{{NOTE FROM REPO}}",
 src:"README.md · {{SECTION}}",
 mx:["{{SHORT COMMAND}}","{{UPDATE_OR_not mentioned in README}}","{{WHAT_YOU_GET}}"]},
{name:"{{TOOL_2_NAME}}",lvl:"{{TOOL_2_LEVEL}}",
 inst:[["{{INSTALL_LABEL}}","{{INSTALL COMMAND FROM README}}"]],
 inv:"{{HOW TO CALL SKILLS IN THIS TOOL}}",
 upd:"{{README does not mention an update command.}}",
 note:"{{NOTE FROM REPO}}",
 src:"README.md · {{SECTION}}",
 mx:["{{SHORT COMMAND}}","{{not mentioned in README}}","{{WHAT_YOU_GET}}"]}
];

/* Flow diagram (#lifeSvg, viewBox 0 0 900 360). Node: id x y w h fill (pastel or #ffffff) dash (optional, 1 = dashed)
   t title, s subtitle, d explanation (click a node), to = target node ids (arrows). A bottom row that is not a sequence: give it a caption. */
var LIFE_META={first:"{{LIFE_STEP_ID}}",caption:"{{CAPTION FOR A NON-SEQUENCE ROW OR EMPTY}}",captionY:204};
var LIFE=[
  {id:"{{LIFE_ENTRY_ID}}",x:16,y:8,w:240,h:44,fill:"#ffffff",dash:1,t:"{{ENTRY TITLE}}",s:"{{SUBTITLE}}",d:"{{EXPLANATION}}",to:[]},
  {id:"{{LIFE_STEP_ID}}",x:16,y:68,w:200,h:70,fill:"#FFE8A3",t:"{{STEP_1}}",s:"{{SKILL}}",d:"{{EXPLANATION}}",to:["{{LIFE_STEP2_ID}}"]},
  {id:"{{LIFE_STEP2_ID}}",x:260,y:68,w:200,h:70,fill:"#BCDCF7",t:"{{STEP_2}}",s:"{{SKILL}}",d:"{{EXPLANATION}}",to:["{{LIFE_STEP3_ID}}"]},
  {id:"{{LIFE_STEP3_ID}}",x:504,y:68,w:200,h:70,fill:"#C3EBD2",t:"{{STEP_3}}",s:"{{SKILL}}",d:"{{EXPLANATION}}",to:[]}
];

/* Invocation diagram (#shipSvg, viewBox -8 -8 916 256). Arrows always point right (target x > source x). */
var SHIP_META={first:"{{SHIP_FIRST_ID}}"};
var SHIPG=[
  {id:"{{SHIP_FIRST_ID}}",x:16,y:80,w:170,h:70,fill:"#FFE8A3",t:"{{TITLE}}",s:"{{SUBTITLE}}",d:"{{EXPLANATION}}",to:["{{SHIP_B_ID}}"]},
  {id:"{{SHIP_B_ID}}",x:260,y:16,w:200,h:70,fill:"#BCDCF7",t:"{{TITLE}}",s:"{{SUBTITLE}}",d:"{{EXPLANATION}}",to:[]},
  {id:"{{SHIP_C_ID}}",x:260,y:144,w:200,h:70,fill:"#DCD1F6",t:"{{TITLE}}",s:"{{SUBTITLE}}",d:"{{EXPLANATION}}",to:[]}
];
