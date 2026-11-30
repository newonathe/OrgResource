// Source-pinned manifest comparison only. No DB connections, SQL execution or archive decryption.
// Native file acquisition and actual restoration are separately required.
import { readFileSync } from "node:fs";
const expectedSource = "d3b5aa746ef6052d63e075a52b80559ccff5386f";
const tables = ["account_recovery_code","allocation","audit_event","cpx_resource_import","department","flyway_schema_history","idempotency_key","invitation","local_credential","membership","organization","ownership_transfer","project","project_request_member","resource","resource_requirement","spring_session","spring_session_attributes","stock_movement","user_account"];
const expectedHistory = [
  [
    1,
    "1",
    "SQL",
    "V1__extended_c1_baseline.sql",
    487101009,
    1
  ],
  [
    2,
    "2",
    "SQL",
    "V2__spring_session_jdbc_mysql.sql",
    1612800101,
    1
  ],
  [
    3,
    "3",
    "SQL",
    "V3__atomic_inventory_ledger.sql",
    333923465,
    1
  ],
  [
    4,
    "4",
    "SQL",
    "V4__c3_contact_images_and_reminders.sql",
    -624773265,
    1
  ],
  [
    5,
    "5",
    "SQL",
    "V5__c4_reminder_dispatch_boundary.sql",
    -1988611187,
    1
  ],
  [
    6,
    "6",
    "SQL",
    "V6__c8_project_leads_and_linked_borrowers.sql",
    1805794784,
    1
  ],
  [
    7,
    "7",
    "SQL",
    "V7__c8_local_demo_provenance.sql",
    -437190484,
    1
  ],
  [
    8,
    "8",
    "SQL",
    "V8__catalog_and_department_affiliation.sql",
    -95515825,
    1
  ],
  [
    9,
    "9",
    "SQL",
    "V9__self_request_identity.sql",
    -2087600430,
    1
  ],
  [
    10,
    "10",
    "SQL",
    "V10__durable_resource_import.sql",
    290369751,
    1
  ],
  [
    11,
    "11",
    "SQL",
    "V11__repeatable_stock_settlements.sql",
    -23050668,
    1
  ]
];
function verifyRestore(bundle){
  const fail=code=>{throw Error(code)};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const hex=s=>typeof s==="string"&&/^[a-f0-9]{64}$/.test(s);
  const uuid=s=>typeof s==="string"&&/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/.test(s);
  if(!bundle||bundle.format!==1||bundle.sourceSha!==expectedSource)fail("SOURCE_IDENTITY");
  if(!hex(bundle.jarSha256)||!hex(bundle.archiveSha256))fail("ARTIFACT_IDENTITY");
  const [before,after,restored]=[bundle.sourceBefore,bundle.sourceAfter,bundle.restored];
  const sessionTables=["spring_session","spring_session_attributes"];
  const normalized=s=>{
    if(!s||!uuid(s.serverUuid)||typeof s.mysqlVersion!=="string"||!/^8\.0\.\d+$/.test(s.mysqlVersion)||
      typeof s.schema!=="string"||!/^orgresource_cpx_[a-f0-9]{12}$/.test(s.schema))fail("FIXTURE_IDENTITY");
    if(!same(s.history,expectedHistory))fail("MIGRATION_HISTORY");
    if(!Array.isArray(s.tables)||s.tables.length!==tables.length)fail("TABLE_INVENTORY");
    const out={};
    for(const row of s.tables){
      if(!row||typeof row.name!=="string"||row.type!=="BASE TABLE")fail("TABLE_TYPE");
      const name=row.name.toLowerCase();
      if(!tables.includes(name)||Object.hasOwn(out,name))fail("TABLE_INVENTORY");
      if(!Number.isSafeInteger(row.rows)||row.rows<0||!hex(row.ddlSha256)||!hex(row.rowsSha256))fail("TABLE_FACT");
      out[name]={rows:row.rows,ddlSha256:row.ddlSha256,rowsSha256:row.rowsSha256};
    }
    if(!same(Object.keys(out).sort(),tables))fail("TABLE_INVENTORY");
    // No claim that an arbitrary supplied digest was computed correctly. The caller
    // must independently acquire actual canonical DDL/row bytes as specified.
    return Object.fromEntries(tables.map(name=>[name,out[name]]));
  };
  const a=normalized(before),b=normalized(after),r=normalized(restored);
  if(before.serverUuid!==after.serverUuid||before.schema!==after.schema||
    before.mysqlVersion!==after.mysqlVersion||before.mysqlVersion!==restored.mysqlVersion||
    before.serverUuid===restored.serverUuid||before.schema===restored.schema)fail("INDEPENDENT_TARGET");
  for(const name of tables){
    if(!same(a[name],b[name]))fail("SOURCE_CHANGED:"+name);
    if(a[name].ddlSha256!==r[name].ddlSha256)fail("DDL_CHANGED:"+name);
    if(sessionTables.includes(name)){
      if(a[name].rows<1||r[name].rows!==0)fail("SESSION_EXCLUSION:"+name);
    }else if(a[name].rows!==r[name].rows||a[name].rowsSha256!==r[name].rowsSha256)fail("ROWS_CHANGED:"+name);
  }
  for(const name of ["organization","resource","project_request_member","cpx_resource_import","allocation","stock_movement","audit_event"])
    if(a[name].rows<1)fail("UNEXERCISED_FIXTURE:"+name);
  return {status:"MANIFEST_MATCH_ONLY",tables:20,durableTables:18,sessionTables:2,migrations:11,
    distinctServers:true,sourceUnchanged:true,archiveSha256:bundle.archiveSha256,jarSha256:bundle.jarSha256};
}
function syntheticTests(){
  const h=n=>n.toString(16).padStart(64,"0");
  const source={serverUuid:"11111111-1111-4111-8111-111111111111",mysqlVersion:"8.0.46",schema:"orgresource_cpx_111111111111",history:expectedHistory.map(x=>[...x]),tables:tables.map((name,i)=>({name,type:"BASE TABLE",rows:1,ddlSha256:h(i+1),rowsSha256:h(i+21)}))};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const restored=clone(source);restored.serverUuid="22222222-2222-4222-8222-222222222222";restored.schema="orgresource_cpx_222222222222";
  for(const row of restored.tables.filter(x=>x.name.startsWith("spring_session"))){row.rows=0;row.rowsSha256=h(99);}
  const good={format:1,sourceSha:expectedSource,jarSha256:h(101),archiveSha256:h(102),sourceBefore:source,sourceAfter:clone(source),restored};
  if(verifyRestore(good).status!=="MANIFEST_MATCH_ONLY")throw Error("positive control");
  const order=clone(good);order.restored.tables.reverse();if(verifyRestore(order).tables!==20)throw Error("order positive");
  const row=(b,s,n)=>b[s].tables.find(x=>x.name===n);
  const cases=[
    ["wrong source",b=>b.sourceSha="wrong","SOURCE_IDENTITY"],
    ["bad archive digest",b=>b.archiveSha256="bad","ARTIFACT_IDENTITY"],
    ["same server",b=>b.restored.serverUuid=b.sourceBefore.serverUuid,"INDEPENDENT_TARGET"],
    ["same schema",b=>b.restored.schema=b.sourceBefore.schema,"INDEPENDENT_TARGET"],
    ["different server patch",b=>b.restored.mysqlVersion="8.0.45","INDEPENDENT_TARGET"],
    ["nonfixture schema",b=>b.restored.schema="production","FIXTURE_IDENTITY"],
    ["missing table",b=>b.restored.tables.pop(),"TABLE_INVENTORY"],
    ["extra table",b=>b.restored.tables.push({...b.restored.tables[0],name:"unknown"}),"TABLE_INVENTORY"],
    ["case alias",b=>b.restored.tables[1].name=b.restored.tables[0].name.toUpperCase(),"TABLE_INVENTORY"],
    ["view replacement",b=>b.restored.tables[0].type="VIEW","TABLE_TYPE"],
    ["bad count",b=>b.restored.tables[0].rows=-1,"TABLE_FACT"],
    ["missing migration",b=>b.restored.history.pop(),"MIGRATION_HISTORY"],
    ["extra migration",b=>b.restored.history.push([12,"12","SQL","V12__fake.sql",0,1]),"MIGRATION_HISTORY"],
    ["wrong checksum",b=>b.restored.history[10][4]++,"MIGRATION_HISTORY"],
    ["failed migration",b=>b.restored.history[10][5]=0,"MIGRATION_HISTORY"],
    ["source row modified",b=>row(b,"sourceAfter","resource").rowsSha256=h(500),"SOURCE_CHANGED:resource"],
    ["source session modified",b=>row(b,"sourceAfter","spring_session").rows=0,"SOURCE_CHANGED:spring_session"],
    ["restored ddl modified",b=>row(b,"restored","stock_movement").ddlSha256=h(500),"DDL_CHANGED:stock_movement"],
    ["same count altered data",b=>row(b,"restored","cpx_resource_import").rowsSha256=h(501),"ROWS_CHANGED:cpx_resource_import"],
    ["row count mismatch",b=>row(b,"restored","project_request_member").rows=0,"ROWS_CHANGED:project_request_member"],
    ["restored session",b=>row(b,"restored","spring_session").rows=1,"SESSION_EXCLUSION:spring_session"],
    ["restored attribute",b=>row(b,"restored","spring_session_attributes").rows=1,"SESSION_EXCLUSION:spring_session_attributes"],
    ["unseeded source session",b=>{row(b,"sourceBefore","spring_session").rows=0;row(b,"sourceAfter","spring_session").rows=0;},"SESSION_EXCLUSION:spring_session"],
    ["empty import fixture",b=>{for(const side of ["sourceBefore","sourceAfter","restored"])row(b,side,"cpx_resource_import").rows=0;},"UNEXERCISED_FIXTURE:cpx_resource_import"]
  ];
  for(const [name,mutate,expected] of cases){const b=clone(good);mutate(b);let actual="NO_REFUSAL";try{verifyRestore(b);}catch(error){actual=error.message;}if(actual!==expected)throw Error(name+": "+actual);}
  return {positive:2,negative:cases.length};
}
export { verifyRestore, syntheticTests };
if (process.argv.length === 3 && process.argv[2] === "--self-test") {
  console.log(JSON.stringify(syntheticTests()));
} else if (process.argv.length === 3) {
  try { console.log(JSON.stringify(verifyRestore(JSON.parse(readFileSync(process.argv[2],"utf8"))))); }
  catch (error) { console.error("V11_MANIFEST_REFUSED:", error.message); process.exitCode=1; }
} else { console.error("Usage: node 230_VERIFY_V11_RESTORE.mjs --self-test | <private-manifest.json>"); process.exitCode=2; }
