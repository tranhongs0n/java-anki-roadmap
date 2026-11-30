"""Backfill Examples and fix stale D: sources on the original 58 OF1 notes (idempotent)."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = {
 "1795751566578": "<pre>core -> JARs -> classpath of platform / tms / crm\n# no separate core server process</pre>",
 "1795751566579": "<pre>of1-core: libraries + ServerApp  (not started alone)\nof1-tms:  JVM process with its own port and DB</pre>",
 "1795751566580": "<pre>of1-platform/webui/host  -> shell, menu, routing\n# loads the crm and tms remote entries</pre>",
 "1795751566581": "<pre>platform :7080   tms :7086   crm :7083\nhost :8080   crm remote :3003   tms remote :3006</pre>",
 "1795751566582": "<pre>http://localhost:8080/*   # valid redirect URI\nhttp://localhost:8080       # web origin</pre>",
 "1795751566583": "<pre>datatpdb + of1_hrm_db + datatp_tms_db + datatp_crm_db</pre>",
 "1795751566584": "<pre>host shell + CRM remote + TMS remote  -> one integrated UI</pre>",
 "1795751566585": "<pre>Browser -> Keycloak (OIDC) -> token -> backend validation</pre>",
 "1795751566586": "<pre>DATATP-COMPANY: BEE VN HPH\n-> ACL lookup for that company</pre>",
 "1795751566587": "<pre>gradle -p of1-core ...\ngradle -p of1-platform ...   # one build per repository</pre>",
 "1795751566588": "<pre>startup -> Liquibase -> DATABASECHANGELOG -> applied changesets</pre>",
 "1795751566589": "<pre>producer -> topic -> consumer\n# an HTTP health check never visits this path</pre>",
 "1795751566590": "<pre>attachment -> S3 object\n# S3 is not a relational business database</pre>",
 "1795751566591": "<pre>/actuator/health  UP\n# DB, ACL, storage and integrations still need checks</pre>",
 "1795751566592": "<pre>Rsbuild: host + CRM remote\nWebpack 5: TMS remote</pre>",
 "1795751566593": "<pre>ERP/              # not a git repository\n  of1-core/.git\n  of1-platform/.git\n  of1-tms/.git</pre>",
 "1795751566594": "<pre>Authorization: Bearer USER_TOKEN\nDATATP-COMPANY: BEE VN HPH</pre>",
 "1795751566595": "<pre>TMS / CRM --HTTP/RPC--> Platform\n# account, company, ACL and shared services</pre>",
 "1795751571197": "<pre>// settings.gradle\nrootProject.name = \"of1-core\"\ninclude(\"module:data\", \"module:http\")</pre>",
 "1795751571198": "<pre>include(\"services:api\")  ->  ./services/api/build.gradle</pre>",
 "1795751571199": "<pre>project(\":legacy\").projectDir = file(\"old/legacy\")\nproject(\":legacy\").name = \"api\"</pre>",
 "1795751571200": "<pre>settings.gradle   // defines which projects exist\n// a root build.gradle is optional</pre>",
 "1795751571201": "<pre>Gradle client JVM  ->  daemon JVM\n# the daemon performs the compilation</pre>",
 "1795751571202": "<pre>org.gradle.jvmargs=-Xmx2g   # change -> new daemon\n# a different Java home also starts a new daemon</pre>",
 "1795751571203": "<pre>daemon: warm JVM + in-memory caches\nfresh:  new JVM + reload + recompile</pre>",
 "1795751571204": "<pre># no toolchain configured -> daemon uses the JDK that launched Gradle\njava -version   # inspect it</pre>",
 "1795751571205": "<pre>java { toolchain { languageVersion = JavaLanguageVersion.of(21) } }</pre>",
 "1795751571206": "<pre>tasks.withType(JavaCompile).configureEach {\n  options.release = 21   // API surface and bytecode target\n}</pre>",
 "1795751571207": "<pre>gradle build     # uses an installed Gradle\n./gradlew build  # unavailable without a wrapper</pre>",
 "1795751571208": "<pre>~/.m2/repository/net/datatp/...   # local artifacts\n# consumers resolve here before Nexus</pre>",
 "1795751807767": "<pre>-- writer updates a row version while reader sees the old one\nBEGIN; SELECT ...;   -- no table lock required</pre>",
 "1795751807768": "<pre>SHOW default_transaction_isolation;   -- read committed</pre>",
 "1795751807769": "<pre>BEGIN ISOLATION LEVEL REPEATABLE READ;\nSELECT ...;   -- same snapshot for the whole transaction</pre>",
 "1795751807770": "<pre>SELECT pg_advisory_lock(42);\n-- application-level mutex, e.g. cron leader election</pre>",
 "1795751807771": "<pre>CREATE ROLE svc_crm;\nGRANT SELECT ON table_name TO svc_crm;   -- privilege on a role</pre>",
 "1795751807772": "<pre>health check: SELECT 1    -- OK\ncron job: UPDATE shedlock  -- permission denied</pre>",
 "1795751812210": "<pre>new -> managed -> detached -> removed\n// persist / remove / clear on EntityManager</pre>",
 "1795751812211": "<pre>EntityManager em = ...;   // first-level cache\nCustomer c = em.find(Customer.class, id);</pre>",
 "1795751812212": "<pre>c.setName(\"new\");   // no em.update() call\n// Hibernate compares a snapshot at flush</pre>",
 "1795751812213": "<pre>tx.commit();   // flush happens before commit\nem.flush();    // explicit flush</pre>",
 "1795751812214": "<pre>// one query for orders + one per order for its customer\n// fix with a fetch join or EntityGraph</pre>",
 "1795751812215": "<pre>hibernate.dialect=org.hibernate.dialect.PostgreSQLDialect\n// SQL generation and type mapping</pre>",
 "1795751812216": "<pre>em.merge(detached);   // UPDATE, not INSERT\n// state is copied onto a managed instance</pre>",
 "1795751812217": "<pre>@OneToMany(orphanRemoval = true)\n// parent.children.remove(child) -> DELETE child</pre>",
 "1795751816679": "<pre>- changeSet:\n    id: 001-create-xml\n    author: dev\n    fileName: db/changelog.xml</pre>",
 "1795751816680": "<pre>changeSet:\n  - createTable: ...   // applied as one unit</pre>",
 "1795751816681": "<pre>SELECT ID, AUTHOR, FILENAME FROM DATABASECHANGELOG;</pre>",
 "1795751816682": "<pre>SELECT * FROM DATABASECHANGELOGLOCK;\n-- only one migration runner at a time</pre>",
 "1795751816683": "<pre>-- recorded checksum differs from current -> validation failure\n-- add a new changeset instead of editing an applied one</pre>",
 "1795751816684": "<pre>-- lock row left locked after a crash\n-- code was fixed but migration still fails until handled</pre>",
 "1795751821179": "<pre>@Transactional(propagation = REQUIRED)\n// existing tx -> join it; none -> start one</pre>",
 "1795751821180": "<pre>@Transactional(readOnly = true)\n// hints flush mode; no dirty-check flush</pre>",
 "1795751821181": "<pre>class S {\n  void a() { b(); }          // proxy bypassed\n  @Transactional void b() {}\n}</pre>",
 "1795751821182": "<pre>// default: RuntimeException and Error\n@Transactional(rollbackFor = Exception.class)</pre>",
 "1795751821183": "<pre>@Transactional(transactionManager = \"tmsTransactionManager\")\n// selects the intended datasource</pre>",
 "1795751821184": "<pre>@Transactional\nvoid f() { db1.save(); db2.save(); }\n// two local transactions, no cross-DB atomicity</pre>",
 "1795751821185": "<pre>@Transactional(isolation = Isolation.SERIALIZABLE)\n// concurrency visibility, not rollback policy</pre>",
 "1795751821186": "<pre>@Transactional\nvoid f() { repo.save(x); }   // no commit -> rolled back\n// also caused by readOnly=true or self-invocation</pre>"
}

def anki(action, params=None):
    req = urllib.request.Request("http://127.0.0.1:8765", data=json.dumps({"action":action,"version":6,"params":params or {}}).encode(), headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def main():
    ledger = json.load(open(os.path.join(HERE,"out","existing-notes.json"),encoding="utf-8"))
    changed = 0
    for n in ledger:
        fields = dict(n["fields"])
        ex = EXAMPLES[str(n["noteId"])]
        src = fields["Source"].replace("D:/erp-overview 1/erp-overview/","C:/Users/OF1VNHAN/Downloads/erp-overview 1/erp-overview/")
        if fields["Example"] == ex and fields["Source"] == src: continue
        fields["Example"], fields["Source"] = ex, src
        anki("updateNoteFields", {"note":{"id":n["noteId"],"fields":fields}})
        changed += 1
    print("updated:", changed)

if __name__ == "__main__": main()
