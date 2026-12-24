/*
** RANACE transaction-level Win32 directory-sync probe.
** Exercises pager COMMIT, injected xSync failure + process-exit recovery,
** and xDelete directory-sync failures after the journal sync has succeeded.
*/
#include "sqlite3.h"
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <bcrypt.h>
#pragma comment(lib, "bcrypt.lib")

typedef HANDLE (WINAPI *PFNCREATEFILEW)(
  LPCWSTR,DWORD,DWORD,LPSECURITY_ATTRIBUTES,DWORD,DWORD,HANDLE);
typedef BOOL (WINAPI *PFNFLUSHFILEBUFFERS)(HANDLE);
static sqlite3_vfs *gVfs;
static PFNCREATEFILEW gCreateFileW;
static PFNFLUSHFILEBUFFERS gFlushFileBuffers;
static HANDLE gDirHandles[128];
static int gNDirHandles, gNDirOpen, gNDirFlush;
static int gFailNextDirOpen, gFailNextDirFlush;
static int gArmOpenFailureAfterFlush, gArmFlushFailureAfterFlush;
static int gFailures;

static void check(int ok, const char *msg){
  printf("%s %s\n", ok ? "ok  " : "FAIL", msg);
  fflush(stdout);
  if( !ok ) gFailures++;
}
static void resetProbe(void){
  gNDirHandles = gNDirOpen = gNDirFlush = 0;
  gFailNextDirOpen = gFailNextDirFlush = 0;
  gArmOpenFailureAfterFlush = gArmFlushFailureAfterFlush = 0;
}
static HANDLE WINAPI probeCreateFileW(
  LPCWSTR name, DWORD access, DWORD share, LPSECURITY_ATTRIBUTES sa,
  DWORD disposition, DWORD flags, HANDLE templ
){
  int isDir = (flags & FILE_FLAG_BACKUP_SEMANTICS)!=0;
  HANDLE h;
  if( isDir ){
    gNDirOpen++;
    if( gFailNextDirOpen ){
      gFailNextDirOpen = 0;
      SetLastError(ERROR_ACCESS_DENIED);
      return INVALID_HANDLE_VALUE;
    }
  }
  h = gCreateFileW(name, access, share, sa, disposition, flags, templ);
  if( isDir && h!=INVALID_HANDLE_VALUE && gNDirHandles<128 ){
    gDirHandles[gNDirHandles++] = h;
  }
  return h;
}
static BOOL WINAPI probeFlushFileBuffers(HANDLE h){
  int i;
  for(i=0; i<gNDirHandles; i++){
    if( gDirHandles[i]==h ){
      BOOL rc;
      gNDirFlush++;
      if( gFailNextDirFlush ){
        gFailNextDirFlush = 0;
        SetLastError(ERROR_INVALID_FUNCTION);
        return FALSE;
      }
      rc = gFlushFileBuffers(h);
      if( rc && gArmOpenFailureAfterFlush ){
        gArmOpenFailureAfterFlush = 0;
        gFailNextDirOpen = 1;
      }
      if( rc && gArmFlushFailureAfterFlush ){
        gArmFlushFailureAfterFlush = 0;
        gFailNextDirFlush = 1;
      }
      return rc;
    }
  }
  return gFlushFileBuffers(h);
}
static int setupVfs(void){
  gVfs = sqlite3_vfs_find("win32");
  if( !gVfs ) return 0;
  gCreateFileW = (PFNCREATEFILEW)GetProcAddress(
      GetModuleHandleA("kernel32.dll"), "CreateFileW");
  gFlushFileBuffers = (PFNFLUSHFILEBUFFERS)GetProcAddress(
      GetModuleHandleA("kernel32.dll"), "FlushFileBuffers");
  if( !gCreateFileW || !gFlushFileBuffers ) return 0;
  if( gVfs->xSetSystemCall(gVfs, "CreateFileW",
      (sqlite3_syscall_ptr)probeCreateFileW)!=SQLITE_OK ) return 0;
  if( gVfs->xSetSystemCall(gVfs, "FlushFileBuffers",
      (sqlite3_syscall_ptr)probeFlushFileBuffers)!=SQLITE_OK ) return 0;
  return 1;
}
static int execSql(sqlite3 *db, const char *sql){
  char *err = 0;
  int rc = sqlite3_exec(db, sql, 0, 0, &err);
  if( rc!=SQLITE_OK ){
    printf("SQL rc=%d extended=%d: %s; SQL=%s\n",
      rc, sqlite3_extended_errcode(db), err ? err : sqlite3_errmsg(db), sql);
    fflush(stdout);
  }
  sqlite3_free(err);
  return rc;
}
static int scalarInt(sqlite3 *db, const char *sql, int *out){
  sqlite3_stmt *st = 0;
  int rc = sqlite3_prepare_v2(db, sql, -1, &st, 0);
  if( rc==SQLITE_OK && sqlite3_step(st)==SQLITE_ROW ){
    *out = sqlite3_column_int(st, 0);
    rc = SQLITE_OK;
  }else if( rc==SQLITE_OK ){
    rc = sqlite3_errcode(db);
  }
  sqlite3_finalize(st);
  return rc;
}
static int integrityOk(sqlite3 *db){
  sqlite3_stmt *st = 0;
  int ok = 0;
  if( sqlite3_prepare_v2(db, "PRAGMA integrity_check", -1, &st, 0)==SQLITE_OK
      && sqlite3_step(st)==SQLITE_ROW ){
    const unsigned char *z = sqlite3_column_text(st, 0);
    ok = z && strcmp((const char*)z, "ok")==0;
  }
  sqlite3_finalize(st);
  return ok;
}
static int openDb(const char *path, sqlite3 **pDb){
  int rc = sqlite3_open_v2(path, pDb,
      SQLITE_OPEN_READWRITE|SQLITE_OPEN_CREATE, "win32");
  if( rc==SQLITE_OK ) sqlite3_extended_result_codes(*pDb, 1);
  return rc;
}
static int prepareDb(const char *path, int baseline){
  sqlite3 *db = 0;
  int rc = openDb(path, &db);
  if( rc==SQLITE_OK ) rc = execSql(db,
      "PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL;"
      "CREATE TABLE IF NOT EXISTS t(x INTEGER); DELETE FROM t;");
  if( rc==SQLITE_OK && baseline ) rc = execSql(db, "INSERT INTO t VALUES(1);");
  if( db ){
    int closeRc = sqlite3_close(db);
    if( rc==SQLITE_OK ) rc = closeRc;
  }
  return rc;
}
static int childCrashBeforeJournalSync(const char *path, int failFlush){
  sqlite3 *db = 0;
  int rc;
  if( !setupVfs() ) ExitProcess(70);
  rc = openDb(path, &db);
  if( rc!=SQLITE_OK ) ExitProcess(71);
  if( execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2);")!=SQLITE_OK )
    ExitProcess(72);
  resetProbe();
  if( failFlush ) gFailNextDirFlush = 1;
  else gFailNextDirOpen = 1;
  rc = execSql(db, "COMMIT;");
  printf("CHILD_COMMIT_RC=%d; EXTENDED=%d; DIR_OPEN=%d; DIR_FLUSH=%d\n",
      rc, sqlite3_extended_errcode(db), gNDirOpen, gNDirFlush);
  fflush(stdout);
  ExitProcess(rc==SQLITE_IOERR_DIR_FSYNC ? 77 : 78);
  return 79;
}
static int launchCrashChild(const char *exe, const char *dbPath, int failFlush){
  char cmd[2048];
  STARTUPINFOA si;
  PROCESS_INFORMATION pi;
  DWORD exitCode = 0;
  memset(&si, 0, sizeof(si));
  memset(&pi, 0, sizeof(pi));
  si.cb = sizeof(si);
  if( snprintf(cmd, sizeof(cmd), "\"%s\" %s \"%s\"",
      exe, failFlush ? "--crash-before-flush" : "--crash-before-sync", dbPath)>=(int)sizeof(cmd) ) return -1;
  if( !CreateProcessA(exe, cmd, 0, 0, TRUE, 0, 0, 0, &si, &pi) ) return -2;
  WaitForSingleObject(pi.hProcess, INFINITE);
  GetExitCodeProcess(pi.hProcess, &exitCode);
  CloseHandle(pi.hThread);
  CloseHandle(pi.hProcess);
  return (int)exitCode;
}
static int testCrashRecovery(const char *exe, const char *dbPath, int failFlush){
  sqlite3 *db = 0;
  int childRc, count = -1, rc;
  DeleteFileA(dbPath);
  DeleteFileA("txn-crash.db-journal");
  check(prepareDb(dbPath, 0)==SQLITE_OK, "T1.0 create baseline database");
  childRc = launchCrashChild(exe, dbPath, failFlush);
  check(childRc==77, failFlush ? "T1F.1 child COMMIT receives directory-flush SQLITE_IOERR_DIR_FSYNC then exits without SQLite close" : "T1O.1 child COMMIT receives directory-open SQLITE_IOERR_DIR_FSYNC then exits without SQLite close");
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, failFlush ? "T1F.2 reopen database after process termination" : "T1O.2 reopen database after process termination");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), failFlush ? "T1F.3 hot-journal recovery leaves integrity_check=ok" : "T1O.3 hot-journal recovery leaves integrity_check=ok");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==0,
      failFlush ? "T1F.4 transaction whose journal FlushFileBuffers failed is absent after recovery" : "T1O.4 transaction whose journal parent open failed is absent after recovery");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath);
  return childRc;
}
static void testPagerCommitUsesCreationSync(const char *dbPath, int armOpenFailure){
  sqlite3 *db = 0;
  int rc, count = -1, openCount, flushCount;
  DeleteFileA(dbPath);
  check(prepareDb(dbPath, 1)==SQLITE_OK, "T2.0 prepare database with baseline row");
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T2.1 open database for pager commit test");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2);");
  check(rc==SQLITE_OK, "T2.2 begin transaction and insert second row");
  resetProbe();
  if( armOpenFailure ) gArmOpenFailureAfterFlush = 1;
  else gArmFlushFailureAfterFlush = 1;
  rc = execSql(db, "COMMIT;");
  openCount = gNDirOpen;
  flushCount = gNDirFlush;
  check(rc==SQLITE_OK,
      armOpenFailure ? "T2.3 pager COMMIT succeeds after journal creation directory sync" : "T2.3 pager COMMIT succeeds after journal creation directory flush");
  check(openCount==1 && flushCount==1,
      "T2.4 pager performs one parent-directory sync for journal creation and no second sync for journal deletion");
  /* The injected second-sync failure must remain unused: SQLite's pager
  ** passes syncDir=0 when deleting the already-synced rollback journal. */
  resetProbe();
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T2.5 reopen database after pager commit");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T2.6 database integrity remains valid after commit");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T2.7 committed row remains present after reopen");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath);
}

static int journalModeIs(sqlite3 *db, const char *mode){
  sqlite3_stmt *st = 0;
  int ok = 0;
  if( sqlite3_prepare_v2(db, "PRAGMA journal_mode", -1, &st, 0)==SQLITE_OK
      && sqlite3_step(st)==SQLITE_ROW ){
    const unsigned char *z = sqlite3_column_text(st, 0);
    ok = z && _stricmp((const char*)z, mode)==0;
  }
  sqlite3_finalize(st);
  return ok;
}
static void testJournalModeReuse(const char *dbPath, const char *mode){
  sqlite3 *db = 0;
  char sql[256], zJournal[MAX_PATH], zWal[MAX_PATH], zShm[MAX_PATH];
  int rc, count = -1, firstOpen, firstFlush, secondOpen, secondFlush;
  DeleteFileA(dbPath);
  snprintf(zJournal, sizeof(zJournal), "%s-journal", dbPath);
  snprintf(zWal, sizeof(zWal), "%s-wal", dbPath);
  snprintf(zShm, sizeof(zShm), "%s-shm", dbPath);
  DeleteFileA(zJournal); DeleteFileA(zWal); DeleteFileA(zShm);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T3.0 open database for alternate journal-mode test");
  if( rc!=SQLITE_OK ) return;
  snprintf(sql, sizeof(sql),
      "PRAGMA journal_mode=%s; PRAGMA synchronous=FULL;", mode);
  rc = execSql(db, sql);
  check(rc==SQLITE_OK && journalModeIs(db, mode),
      "T3.1 requested alternate journal mode is active with FULL synchronous");
  resetProbe();
  rc = execSql(db, "CREATE TABLE t(x INTEGER); INSERT INTO t VALUES(1);");
  check(rc==SQLITE_OK, "T3.2 create table and commit initial row");
  firstOpen = gNDirOpen;
  firstFlush = gNDirFlush;
  check(firstOpen==1 && firstFlush==1,
      "T3.3 first journal/WAL file creation syncs its parent directory once");
  resetProbe();
  rc = execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2); COMMIT;");
  check(rc==SQLITE_OK, "T3.4 subsequent transaction commits in the same journal mode");
  secondOpen = gNDirOpen;
  secondFlush = gNDirFlush;
  check(secondOpen==0 && secondFlush==0,
      "T3.5 reuse of the existing journal/WAL file does not repeat parent-directory creation sync");
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T3.6 reopen alternate journal-mode database");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T3.7 alternate journal-mode integrity_check remains ok");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T3.8 both committed rows remain present after reopen");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath);
  DeleteFileA(zJournal); DeleteFileA(zWal); DeleteFileA(zShm);
}


static int childDispatcherClaim(const char *path, const char *readyName,
    const char *goName, const char *owner){
  sqlite3 *db = 0;
  HANDLE ready = OpenEventA(EVENT_MODIFY_STATE, FALSE, readyName);
  HANDLE go = OpenEventA(SYNCHRONIZE, FALSE, goName);
  int rc, changed = -1;
  if( !ready || !go ) ExitProcess(110);
  if( !setupVfs() ) ExitProcess(111);
  rc = openDb(path, &db);
  if( rc!=SQLITE_OK ) ExitProcess(112);
  sqlite3_busy_timeout(db, 10000);
  SetEvent(ready);
  if( WaitForSingleObject(go, 10000)!=WAIT_OBJECT_0 ) ExitProcess(113);
  rc = execSql(db, "BEGIN IMMEDIATE;");
  if( rc==SQLITE_OK ){
    char sql[512];
    snprintf(sql, sizeof(sql),
        "UPDATE task_claim SET state='CLAIMED',owner='%s',"
        "generation=generation+1,lease_until=1000 "
        "WHERE task_id='race-task' AND state='PENDING';", owner);
    rc = execSql(db, sql);
  }
  if( rc==SQLITE_OK ) rc = scalarInt(db, "SELECT changes()", &changed);
  if( rc==SQLITE_OK ) rc = execSql(db, "COMMIT;");
  else execSql(db, "ROLLBACK;");
  printf("CLAIM_WORKER=%s; RC=%d; CHANGED=%d; EXTENDED=%d\n",
      owner, rc, changed, sqlite3_extended_errcode(db));
  fflush(stdout);
  sqlite3_close(db);
  CloseHandle(ready); CloseHandle(go);
  if( rc!=SQLITE_OK ) ExitProcess(114);
  ExitProcess(changed==1 ? 0 : (changed==0 ? 10 : 115));
  return 116;
}
static int hmacSha256Hex(const char *key,const char *message,char out[65]){
  BCRYPT_ALG_HANDLE alg=0;
  BCRYPT_HASH_HANDLE hash=0;
  DWORD objectLen=0,resultLen=0;
  PUCHAR object=0,digest=0;
  NTSTATUS status;
  char *p;
  static const char hex[]="0123456789abcdef";
  int i,ok=0;
  status=BCryptOpenAlgorithmProvider(&alg,BCRYPT_SHA256_ALGORITHM,0,BCRYPT_ALG_HANDLE_HMAC_FLAG);
  if(!BCRYPT_SUCCESS(status)) goto done;
  status=BCryptGetProperty(alg,BCRYPT_OBJECT_LENGTH,(PUCHAR)&objectLen,sizeof(objectLen),&resultLen,0);
  if(!BCRYPT_SUCCESS(status) || objectLen==0) goto done;
  object=(PUCHAR)HeapAlloc(GetProcessHeap(),HEAP_ZERO_MEMORY,objectLen);
  digest=(PUCHAR)HeapAlloc(GetProcessHeap(),HEAP_ZERO_MEMORY,32);
  if(!object || !digest) goto done;
  status=BCryptCreateHash(alg,&hash,object,objectLen,(PUCHAR)key,(ULONG)strlen(key),0);
  if(!BCRYPT_SUCCESS(status)) goto done;
  status=BCryptHashData(hash,(PUCHAR)message,(ULONG)strlen(message),0);
  if(!BCRYPT_SUCCESS(status)) goto done;
  status=BCryptFinishHash(hash,digest,32,0);
  if(!BCRYPT_SUCCESS(status)) goto done;
  for(i=0;i<32;i++){out[i*2]=hex[digest[i]>>4];out[i*2+1]=hex[digest[i]&15];}
  out[64]=0;ok=1;
done:
  if(hash) BCryptDestroyHash(hash);
  if(alg) BCryptCloseAlgorithmProvider(alg,0);
  if(object) HeapFree(GetProcessHeap(),0,object);
  if(digest) HeapFree(GetProcessHeap(),0,digest);
  return ok;
}
static int secureRandomNonce(char out[33]){
  unsigned char bytes[16];
  static const char hex[]="0123456789abcdef";
  NTSTATUS status=BCryptGenRandom(0,bytes,sizeof(bytes),BCRYPT_USE_SYSTEM_PREFERRED_RNG);
  int i;
  if(!BCRYPT_SUCCESS(status)) return 0;
  for(i=0;i<16;i++){out[i*2]=hex[bytes[i]>>4];out[i*2+1]=hex[bytes[i]&15];}
  out[32]=0;
  return 1;
}
static void receiptCanonicalV2(char *out,size_t cap,const char *version,
    const char *algorithm,const char *keyId,const char *issuer,const char *audience,
    const char *operation,const char *effect,const char *digest,int generation,
    const char *nonce,long long issued,long long expires){
  snprintf(out,cap,"%s|%s|%s|%s|%s|%s|%s|%s|%d|%s|%lld|%lld",
    version,algorithm,keyId,issuer,audience,operation,effect,digest,generation,
    nonce,issued,expires);
}
static int verifyReceiptV2(sqlite3 *db,const char *expectedIssuer,const char *expectedAudience,
    const char *expectedOperation,const char *expectedEffect,const char *expectedDigest,
    int expectedGeneration,const char *version,const char *algorithm,const char *keyId,
    const char *issuer,const char *audience,const char *operation,const char *effect,
    const char *digest,int generation,const char *nonce,long long issued,long long expires,
    long long now,const char *mac){
  sqlite3_stmt *st=0;
  char key[256],canonical[1400],expectedMac[65],sql[1800];
  int rc,step;
  key[0]=0;
  if(strcmp(version,"R1") || strcmp(algorithm,"HMAC-SHA256")) return 0;
  if(strcmp(issuer,expectedIssuer) || strcmp(audience,expectedAudience) ||
     strcmp(operation,expectedOperation) || strcmp(effect,expectedEffect) ||
     strcmp(digest,expectedDigest) || generation!=expectedGeneration ||
     !nonce[0] || expires<now || issued>now || expires<issued) return 0;
  rc=sqlite3_prepare_v2(db,
      "SELECT secret FROM receipt_keys WHERE key_id=?1 AND algorithm='HMAC-SHA256' AND state IN ('ACTIVE','OVERLAP')",
      -1,&st,0);
  if(rc!=SQLITE_OK)return 0;
  sqlite3_bind_text(st,1,keyId,-1,SQLITE_TRANSIENT);
  step=sqlite3_step(st);
  if(step==SQLITE_ROW) snprintf(key,sizeof(key),"%s",sqlite3_column_text(st,0));
  sqlite3_finalize(st);
  if(!key[0])return 0;
  receiptCanonicalV2(canonical,sizeof(canonical),version,algorithm,keyId,issuer,audience,
      operation,effect,digest,generation,nonce,issued,expires);
  if(!hmacSha256Hex(key,canonical,expectedMac) || !constantTimeHexEqual(expectedMac,mac))return 0;
  snprintf(sql,sizeof(sql),
      "INSERT INTO receipt_seen_v2(nonce,key_id,operation_id,receipt_mac) VALUES('%s','%s','%s','%s');",
      nonce,keyId,operation,mac);
  return execSql(db,sql)==SQLITE_OK;
}
static void testReceiptLedgerFullFailClosed(const char *dbPath){
  sqlite3 *db=0;
  char zWal[MAX_PATH],zShm[MAX_PATH],canonical[1400],mac[65],sql[512],nonce[64];
  int rc,fullSeen=0,i,accepted,count=-1,maxPages=-1;
  const char *key="FIXTURE-KEY-B-DO-NOT-USE";
  const char *issuer="sink://lihuo-test-sink",*audience="dispatcher://rana-beta1";
  const char *operation="op-t24-pending",*effect="effect-t24",*digest="sha256:request-T24";
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T24.0 open bounded-page replay-ledger fixture");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,"PRAGMA page_size=512; PRAGMA journal_mode=DELETE; PRAGMA max_page_count=12;"
    "CREATE TABLE receipt_keys(key_id TEXT PRIMARY KEY,algorithm TEXT NOT NULL,secret TEXT NOT NULL,state TEXT NOT NULL);"
    "CREATE TABLE receipt_seen_v2(nonce TEXT PRIMARY KEY,key_id TEXT NOT NULL,operation_id TEXT NOT NULL,receipt_mac TEXT NOT NULL);"
    "CREATE TABLE dispatch_task(operation_id TEXT PRIMARY KEY,state TEXT NOT NULL);"
    "INSERT INTO receipt_keys VALUES('key-B','HMAC-SHA256','FIXTURE-KEY-B-DO-NOT-USE','ACTIVE');"
    "INSERT INTO dispatch_task VALUES('op-t24-pending','PENDING');");
  check(rc==SQLITE_OK,"T24.1 initialize compact database and valid receipt metadata");
  check(scalarInt(db,"PRAGMA max_page_count",&maxPages)==SQLITE_OK&&maxPages==12,
    "T24.2 enforce deterministic maximum database page count");
  for(i=0;i<500;i++){
    snprintf(nonce,sizeof(nonce),"pad-%06d",i);
    snprintf(sql,sizeof(sql),"INSERT INTO receipt_seen_v2 VALUES('%s','key-B','pad-operation','0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef');",nonce);
    rc=execSql(db,sql);
    if(rc==SQLITE_FULL){fullSeen=1;break;}
    if(rc!=SQLITE_OK)break;
  }
  check(fullSeen,"T24.3 fill replay ledger until SQLite returns SQLITE_FULL");
  receiptCanonicalV2(canonical,sizeof(canonical),"R1","HMAC-SHA256","key-B",issuer,audience,
      operation,effect,digest,6,"nonce-t24-full",5000,5100);
  check(hmacSha256Hex(key,canonical,mac),"T24.4 prepare cryptographically valid receipt while ledger is full");
  rc=execSql(db,"BEGIN;");
  check(rc==SQLITE_OK,"T24.5 begin receipt verification transaction");
  accepted=verifyReceiptV2(db,issuer,audience,operation,effect,digest,6,
      "R1","HMAC-SHA256","key-B",issuer,audience,operation,effect,digest,6,
      "nonce-t24-full",5000,5100,5050,mac);
  check(!accepted,"T24.6 SQLITE_FULL on nonce consumption causes receipt rejection");
  execSql(db,"ROLLBACK;");
  count=-1;
  check(scalarInt(db,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-t24-pending' AND state='PENDING'",&count)==SQLITE_OK&&count==1,
      "T24.7 full replay ledger leaves operation PENDING");
  check(integrityOk(db),"T24.8 full replay ledger database integrity_check=ok");
  sqlite3_close(db);db=0;
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static void testReceiptLedgerBusyAndReadonly(const char *dbPath){
  sqlite3 *db=0,*blocker=0,*ro=0;
  char zWal[MAX_PATH],zShm[MAX_PATH],canonical[1400],mac[65];
  int rc,accepted,count=-1;
  const char *key="FIXTURE-KEY-B-DO-NOT-USE";
  const char *issuer="sink://lihuo-test-sink",*audience="dispatcher://rana-beta1";
  const char *operation="op-t23-pending",*effect="effect-t23",*digest="sha256:request-T23";
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T23.0 open replay-ledger failure-mode fixture");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,"PRAGMA journal_mode=WAL;"
    "CREATE TABLE receipt_keys(key_id TEXT PRIMARY KEY,algorithm TEXT NOT NULL,secret TEXT NOT NULL,state TEXT NOT NULL);"
    "CREATE TABLE receipt_seen_v2(nonce TEXT PRIMARY KEY,key_id TEXT NOT NULL,operation_id TEXT NOT NULL,receipt_mac TEXT NOT NULL);"
    "CREATE TABLE dispatch_task(operation_id TEXT PRIMARY KEY,state TEXT NOT NULL);"
    "INSERT INTO receipt_keys VALUES('key-B','HMAC-SHA256','FIXTURE-KEY-B-DO-NOT-USE','ACTIVE');"
    "INSERT INTO dispatch_task VALUES('op-t23-pending','PENDING');");
  check(rc==SQLITE_OK,"T23.1 initialize receipt key, nonce ledger and pending operation");
  sqlite3_close(db);db=0;
  receiptCanonicalV2(canonical,sizeof(canonical),"R1","HMAC-SHA256","key-B",issuer,audience,
      operation,effect,digest,5,"nonce-t23-busy",4000,4100);
  check(hmacSha256Hex(key,canonical,mac),"T23.2 prepare valid receipt for busy-ledger test");
  rc=openDb(dbPath,&blocker);
  check(rc==SQLITE_OK,"T23.3 open competing writer connection");
  if(rc==SQLITE_OK){
    sqlite3_busy_timeout(blocker,1000);
    rc=execSql(blocker,"BEGIN IMMEDIATE;");
    check(rc==SQLITE_OK,"T23.4 acquire replay-ledger write lock from competing connection");
  }
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T23.5 open verifier connection while writer lock held");
  if(rc==SQLITE_OK){
    sqlite3_busy_timeout(db,50);
    rc=execSql(db,"BEGIN;");
    check(rc==SQLITE_OK,"T23.6 begin verifier transaction before ledger write");
    accepted=verifyReceiptV2(db,issuer,audience,operation,effect,digest,5,
      "R1","HMAC-SHA256","key-B",issuer,audience,operation,effect,digest,5,
      "nonce-t23-busy",4000,4100,4050,mac);
    check(!accepted,"T23.7 SQLITE_BUSY on nonce-ledger write causes receipt rejection");
    execSql(db,"ROLLBACK;");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-t23-pending' AND state='PENDING'",&count)==SQLITE_OK&&count==1,
      "T23.8 busy-ledger failure leaves operation PENDING");
    sqlite3_close(db);db=0;
  }
  if(blocker){execSql(blocker,"ROLLBACK;");sqlite3_close(blocker);blocker=0;}
  rc=sqlite3_open_v2(dbPath,&ro,SQLITE_OPEN_READONLY,0);
  check(rc==SQLITE_OK,"T23.9 open replay ledger in read-only mode");
  if(rc==SQLITE_OK){
    receiptCanonicalV2(canonical,sizeof(canonical),"R1","HMAC-SHA256","key-B",issuer,audience,
      operation,effect,digest,5,"nonce-t23-readonly",4000,4100);
    check(hmacSha256Hex(key,canonical,mac),"T23.10 prepare valid receipt for read-only ledger test");
    accepted=verifyReceiptV2(ro,issuer,audience,operation,effect,digest,5,
      "R1","HMAC-SHA256","key-B",issuer,audience,operation,effect,digest,5,
      "nonce-t23-readonly",4000,4100,4050,mac);
    check(!accepted,"T23.11 SQLITE_READONLY nonce-ledger write causes receipt rejection");
    sqlite3_close(ro);ro=0;
  }
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T23.12 reopen writable Dispatcher state after ledger failures");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-t23-pending' AND state='PENDING'",&count)==SQLITE_OK&&count==1,
      "T23.13 neither busy nor read-only ledger failure permits DONE");
    check(integrityOk(db),"T23.14 failure-mode database integrity_check=ok");
    sqlite3_close(db);db=0;
  }
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static void testReceiptCrashAtomicRollback(const char *exe,const char *dbPath){
  sqlite3 *db=0;
  char zWal[MAX_PATH],zShm[MAX_PATH],readyName[160],goName[160];
  HANDLE ready=0,go=0;
  PROCESS_INFORMATION pi;
  DWORD wait=WAIT_FAILED,exitCode=99;
  int rc,count=-1,started;
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T22.0 open receipt crash-atomicity fixture");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,
    "CREATE TABLE receipt_keys(key_id TEXT PRIMARY KEY,algorithm TEXT NOT NULL,secret TEXT NOT NULL,state TEXT NOT NULL);"
    "CREATE TABLE receipt_seen_v2(nonce TEXT PRIMARY KEY,key_id TEXT NOT NULL,operation_id TEXT NOT NULL,receipt_mac TEXT NOT NULL);"
    "CREATE TABLE dispatch_task(operation_id TEXT PRIMARY KEY,state TEXT NOT NULL);"
    "INSERT INTO receipt_keys VALUES('key-B','HMAC-SHA256','FIXTURE-KEY-B-DO-NOT-USE','ACTIVE');"
    "INSERT INTO dispatch_task VALUES('op-t21-race','PENDING');");
  check(rc==SQLITE_OK,"T22.1 initialize valid key, replay ledger and pending operation");
  sqlite3_close(db);db=0;
  snprintf(readyName,sizeof(readyName),"Local\\RANACE_T22_READY_%lu",GetCurrentProcessId());
  snprintf(goName,sizeof(goName),"Local\\RANACE_T22_GO_%lu",GetCurrentProcessId());
  ready=CreateEventA(0,TRUE,FALSE,readyName);go=CreateEventA(0,TRUE,FALSE,goName);
  check(ready!=0&&go!=0,"T22.2 create process termination barrier");
  started=(ready&&go)?startAtomicReceiptWorker(exe,dbPath,readyName,goName,
      "nonce-t22-crash-before-state",1,&pi):0;
  check(started==1,"T22.3 launch worker configured to terminate after nonce insert before task update");
  if(started){
    wait=WaitForSingleObject(ready,10000);
    check(wait==WAIT_OBJECT_0,"T22.4 crash-window worker signals ready");
    if(wait==WAIT_OBJECT_0)SetEvent(go);
    WaitForSingleObject(pi.hProcess,INFINITE);
    GetExitCodeProcess(pi.hProcess,&exitCode);
    CloseHandle(pi.hThread);CloseHandle(pi.hProcess);
  }else{
    check(0,"T22.4 crash-window worker readiness");
  }
  check(exitCode==88,"T22.5 worker terminates after nonce insert but before transaction COMMIT and task update");
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T22.6 reopen after process termination inside receipt transaction");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM receipt_seen_v2 WHERE nonce='nonce-t22-crash-before-state'",&count)==SQLITE_OK&&count==0,
      "T22.7 uncommitted nonce consumption is rolled back after process termination");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-t21-race' AND state='PENDING'",&count)==SQLITE_OK&&count==1,
      "T22.8 Dispatcher operation remains PENDING after crash before atomic commit");
    check(integrityOk(db),"T22.9 receipt and Dispatcher database integrity_check=ok");
    sqlite3_close(db);db=0;
  }
  if(ready)CloseHandle(ready);if(go)CloseHandle(go);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static void testAtomicReceiptConsumption(const char *exe,const char *dbPath){
  sqlite3 *db=0;
  char zWal[MAX_PATH],zShm[MAX_PATH],readyName[2][160],goName[160];
  HANDLE ready[2]={0,0},go=0;
  PROCESS_INFORMATION pi[2];
  DWORD waits[2],exits[2];
  int rc,i,started[2],count=-1,accepted;
  char canonical[1400],mac[65];
  const char *key="FIXTURE-KEY-B-DO-NOT-USE";
  const char *nonce="nonce-t21-crash-atomic-001";
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T21.0 open atomic receipt consumption fixture");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,
    "CREATE TABLE receipt_keys(key_id TEXT PRIMARY KEY,algorithm TEXT NOT NULL,secret TEXT NOT NULL,state TEXT NOT NULL);"
    "CREATE TABLE receipt_seen_v2(nonce TEXT PRIMARY KEY,key_id TEXT NOT NULL,operation_id TEXT NOT NULL,receipt_mac TEXT NOT NULL);"
    "CREATE TABLE dispatch_task(operation_id TEXT PRIMARY KEY,state TEXT NOT NULL);"
    "INSERT INTO receipt_keys VALUES('key-B','HMAC-SHA256','FIXTURE-KEY-B-DO-NOT-USE','ACTIVE');"
    "INSERT INTO dispatch_task VALUES('op-t21-race','PENDING');");
  check(rc==SQLITE_OK,"T21.1 initialize key registry, replay ledger and PENDING Dispatcher operation");
  sqlite3_close(db);db=0;
  snprintf(goName,sizeof(goName),"Local\\RANACE_T21_GO_%lu",GetCurrentProcessId());
  go=CreateEventA(0,TRUE,FALSE,goName);
  check(go!=0,"T21.2 create same-nonce race release barrier");
  for(i=0;i<2;i++){
    snprintf(readyName[i],sizeof(readyName[i]),"Local\\RANACE_T21_READY_%lu_%d",GetCurrentProcessId(),i);
    ready[i]=CreateEventA(0,TRUE,FALSE,readyName[i]);
    started[i]=(go && ready[i])?startAtomicReceiptWorker(exe,dbPath,readyName[i],goName,
        "nonce-t21-race-shared-001",0,&pi[i]):0;
    check(ready[i]!=0 && started[i]==1,"T21.3 launch independent receipt-verifier process");
  }
  for(i=0;i<2;i++){
    waits[i]=started[i]?WaitForSingleObject(ready[i],10000):WAIT_FAILED;
    check(waits[i]==WAIT_OBJECT_0,"T21.4 both receipt workers ready before simultaneous release");
  }
  if(go)SetEvent(go);
  for(i=0;i<2;i++){
    exits[i]=99;
    if(started[i]){
      WaitForSingleObject(pi[i].hProcess,INFINITE);
      GetExitCodeProcess(pi[i].hProcess,&exits[i]);
      CloseHandle(pi[i].hThread);CloseHandle(pi[i].hProcess);
    }
    check(exits[i]==0||exits[i]==10,"T21.5 receipt worker returns accepted or duplicate-replay rejection");
  }
  check((exits[0]==0&&exits[1]==10)||(exits[0]==10&&exits[1]==0),
      "T21.6 concurrent same-nonce receipts produce exactly one winner");
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T21.7 reopen after concurrent nonce race");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM receipt_seen_v2 WHERE nonce='nonce-t21-race-shared-001'",&count)==SQLITE_OK&&count==1,
      "T21.8 replay ledger contains exactly one consumed nonce");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-t21-race' AND state='DONE'",&count)==SQLITE_OK&&count==1,
      "T21.9 accepted receipt and Dispatcher DONE transition commit atomically");
    rc=execSql(db,"INSERT INTO dispatch_task VALUES('op-t21-ledger-down','PENDING');");
    check(rc==SQLITE_OK,"T21.10 create second pending operation for replay-ledger outage");
    receiptCanonicalV2(canonical,sizeof(canonical),"R1","HMAC-SHA256","key-B",
      "sink://lihuo-test-sink","dispatcher://rana-beta1","op-t21-ledger-down","effect-t21-ledger-down",
      "sha256:request-T21-ledger-down",4,"nonce-ledger-unavailable",3000,3100);
    check(hmacSha256Hex(key,canonical,mac),"T21.11 prepare valid receipt for replay-ledger outage test");
    rc=execSql(db,"DROP TABLE receipt_seen_v2;");
    check(rc==SQLITE_OK,"T21.12 simulate unavailable replay ledger");
    rc=execSql(db,"BEGIN IMMEDIATE;");
    accepted=verifyReceiptV2(db,"sink://lihuo-test-sink","dispatcher://rana-beta1",
      "op-t21-ledger-down","effect-t21-ledger-down","sha256:request-T21-ledger-down",4,
      "R1","HMAC-SHA256","key-B","sink://lihuo-test-sink","dispatcher://rana-beta1",
      "op-t21-ledger-down","effect-t21-ledger-down","sha256:request-T21-ledger-down",4,"nonce-ledger-unavailable",3000,3100,3050,mac);
    check(!accepted,"T21.13 replay-ledger unavailable causes receipt verification to fail closed");
    execSql(db,"ROLLBACK;");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-t21-ledger-down' AND state='PENDING'",&count)==SQLITE_OK&&count==1,
      "T21.14 ledger failure leaves operation PENDING and never marks DONE");
    check(integrityOk(db),"T21.15 Dispatcher and key registry integrity_check=ok");
    sqlite3_close(db);db=0;
  }
  if(go)CloseHandle(go);
  for(i=0;i<2;i++)if(ready[i])CloseHandle(ready[i]);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static void testReceiptKeyRotationAndCsprng(const char *dbPath){
  sqlite3 *db=0;
  char nonceA[33],nonceB[33],canonical[1400],macA[65],macB[65],zWal[MAX_PATH],zShm[MAX_PATH];
  int rc,ok,count=-1;
  const char *issuer="sink://lihuo-test-sink",*audience="dispatcher://rana-beta1";
  const char *operation="op-t20-001",*effect="effect-t20-001",*digest="sha256:request-T20";
  const long long issued=2000,expires=2100,now=2050;
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T20.0 open receipt key-rotation and CSPRNG ledger");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,
    "CREATE TABLE receipt_keys(key_id TEXT PRIMARY KEY,algorithm TEXT NOT NULL,secret TEXT NOT NULL,state TEXT NOT NULL);"
    "CREATE TABLE receipt_seen_v2(nonce TEXT PRIMARY KEY,key_id TEXT NOT NULL,operation_id TEXT NOT NULL,receipt_mac TEXT NOT NULL);"
    "INSERT INTO receipt_keys VALUES('key-A','HMAC-SHA256','FIXTURE-KEY-A-DO-NOT-USE','OVERLAP');"
    "INSERT INTO receipt_keys VALUES('key-B','HMAC-SHA256','FIXTURE-KEY-B-DO-NOT-USE','ACTIVE');");
  check(rc==SQLITE_OK,"T20.1 create explicit key identity and overlap/revocation state registry");
  check(secureRandomNonce(nonceA)&&secureRandomNonce(nonceB),"T20.2 generate two 128-bit nonces using Windows system-preferred CSPRNG");
  check(strcmp(nonceA,nonceB)!=0,"T20.3 independent CSPRNG nonces differ in this execution");
  receiptCanonicalV2(canonical,sizeof(canonical),"R1","HMAC-SHA256","key-A",issuer,audience,
      operation,effect,digest,3,nonceA,issued,expires);
  check(hmacSha256Hex("FIXTURE-KEY-A-DO-NOT-USE",canonical,macA),
      "T20.4 create versioned receipt under overlapping key-A");
  ok=verifyReceiptV2(db,issuer,audience,operation,effect,digest,3,"R1","HMAC-SHA256","key-A",
      issuer,audience,operation,effect,digest,3,nonceA,issued,expires,now,macA);
  check(ok,"T20.5 accept key-A receipt during configured rotation overlap");
  receiptCanonicalV2(canonical,sizeof(canonical),"R1","HMAC-SHA256","key-B",issuer,audience,
      operation,effect,digest,3,nonceB,issued,expires);
  check(hmacSha256Hex("FIXTURE-KEY-B-DO-NOT-USE",canonical,macB),
      "T20.6 create receipt under replacement key-B");
  ok=verifyReceiptV2(db,issuer,audience,operation,effect,digest,3,"R1","HMAC-SHA256","key-B",
      issuer,audience,operation,effect,digest,3,nonceB,issued,expires,now,macB);
  check(ok,"T20.7 accept replacement key-B receipt");
  rc=execSql(db,"UPDATE receipt_keys SET state='REVOKED' WHERE key_id='key-A';");
  check(rc==SQLITE_OK,"T20.8 revoke retired key-A");
  ok=verifyReceiptV2(db,issuer,audience,operation,effect,digest,3,"R1","HMAC-SHA256","key-A",
      issuer,audience,operation,effect,digest,3,"nonce-after-revoke",issued,expires,now,macA);
  check(!ok,"T20.9 reject key-A after revocation");
  ok=verifyReceiptV2(db,issuer,audience,operation,effect,digest,3,"R1","HMAC-SHA256","unknown-key",
      issuer,audience,operation,effect,digest,3,"nonce-unknown-key",issued,expires,now,macB);
  check(!ok,"T20.10 reject unknown key ID");
  ok=verifyReceiptV2(db,issuer,audience,operation,effect,digest,3,"R0","HMAC-SHA256","key-B",
      issuer,audience,operation,effect,digest,3,"nonce-downgrade",issued,expires,now,macB);
  check(!ok,"T20.11 reject unsupported receipt version downgrade");
  ok=verifyReceiptV2(db,issuer,audience,operation,effect,digest,3,"R1","HMAC-SHA1","key-B",
      issuer,audience,operation,effect,digest,3,"nonce-alg-downgrade",issued,expires,now,macB);
  check(!ok,"T20.12 reject algorithm downgrade");
  ok=verifyReceiptV2(db,issuer,audience,operation,effect,digest,3,"R1","HMAC-SHA256","key-B",
      issuer,audience,operation,effect,digest,3,nonceB,issued,expires,now,macB);
  check(!ok,"T20.13 reject replay of key-B nonce across rotation-aware verifier");
  count=-1;
  check(scalarInt(db,"SELECT count(*) FROM receipt_seen_v2",&count)==SQLITE_OK&&count==2,
      "T20.14 only accepted key-A overlap and key-B receipts are consumed");
  check(integrityOk(db),"T20.15 key registry and replay ledger integrity_check=ok");
  sqlite3_close(db);db=0;
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static int constantTimeHexEqual(const char *a,const char *b){
  unsigned int diff=0;
  int i;
  if(strlen(a)!=64 || strlen(b)!=64) return 0;
  for(i=0;i<64;i++) diff|=(unsigned char)a[i]^(unsigned char)b[i];
  return diff==0;
}
static void receiptCanonical(char *out,size_t cap,const char *issuer,const char *audience,
    const char *operation,const char *effect,const char *digest,int generation,
    const char *nonce,long long issued,long long expires){
  snprintf(out,cap,"%s|%s|%s|%s|%s|%d|%s|%lld|%lld",
    issuer,audience,operation,effect,digest,generation,nonce,issued,expires);
}
static int verifyAndConsumeReceipt(sqlite3 *db,const char *key,
    const char *expectedIssuer,const char *expectedAudience,
    const char *expectedOperation,const char *expectedEffect,const char *expectedDigest,
    int expectedGeneration,const char *issuer,const char *audience,
    const char *operation,const char *effect,const char *digest,int generation,
    const char *nonce,long long issued,long long expires,long long now,const char *mac){
  char canonical[1200],expectedMac[65],sql[1800];
  int rc,changed=-1;
  if(strcmp(issuer,expectedIssuer)!=0 || strcmp(audience,expectedAudience)!=0 ||
     strcmp(operation,expectedOperation)!=0 || strcmp(effect,expectedEffect)!=0 ||
     strcmp(digest,expectedDigest)!=0 || generation!=expectedGeneration ||
     !nonce[0] || expires<now || issued>now || expires<issued) return 0;
  receiptCanonical(canonical,sizeof(canonical),issuer,audience,operation,effect,digest,
      generation,nonce,issued,expires);
  if(!hmacSha256Hex(key,canonical,expectedMac) || !constantTimeHexEqual(expectedMac,mac)) return 0;
  snprintf(sql,sizeof(sql),
    "INSERT INTO receipt_seen(nonce,operation_id,receipt_mac) VALUES('%s','%s','%s');",
    nonce,operation,mac);
  rc=execSql(db,sql);
  if(rc!=SQLITE_OK) return 0;
  rc=scalarInt(db,"SELECT changes()",&changed);
  return rc==SQLITE_OK && changed==1;
}
static void testReceiptOriginBindingAndReplay(const char *dbPath){
  sqlite3 *db=0;
  const char *key="RANACE-T19-TEST-ONLY-KEY-NOT-FOR-PRODUCTION";
  char canonical[1200],mac[65],badMac[65],zWal[MAX_PATH],zShm[MAX_PATH];
  int rc,ok,count=-1;
  const char *issuer="sink://lihuo-test-sink";
  const char *audience="dispatcher://rana-beta1";
  const char *operation="op-t19-001";
  const char *effect="effect-t19-001";
  const char *digest="sha256:request-A";
  const char *nonce="nonce-20261224-0001";
  const long long issued=1000,expires=1100,now=1050;
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);
  snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T19.0 open receipt origin/replay ledger");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,"CREATE TABLE receipt_seen(nonce TEXT PRIMARY KEY,operation_id TEXT NOT NULL,receipt_mac TEXT NOT NULL);");
  check(rc==SQLITE_OK,"T19.1 create unique nonce consumption ledger");
  receiptCanonical(canonical,sizeof(canonical),issuer,audience,operation,effect,digest,2,nonce,issued,expires);
  check(hmacSha256Hex(key,canonical,mac),"T19.2 create HMAC-SHA256 test receipt with canonical bound fields");
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    issuer,audience,operation,effect,digest,2,nonce,issued,expires,now,mac);
  check(ok,"T19.3 accept valid origin, audience, operation, effect, digest, generation, nonce and HMAC");
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    issuer,audience,operation,effect,digest,2,nonce,issued,expires,now,mac);
  check(!ok,"T19.4 reject replayed nonce even when receipt HMAC remains valid");
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    "sink://attacker",audience,operation,effect,digest,2,"nonce-origin",issued,expires,now,mac);
  check(!ok,"T19.5 reject wrong receipt issuer/origin");
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    issuer,"dispatcher://other",operation,effect,digest,2,"nonce-audience",issued,expires,now,mac);
  check(!ok,"T19.6 reject wrong receipt audience");
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    issuer,audience,operation,effect,"sha256:request-B",2,"nonce-digest",issued,expires,now,mac);
  check(!ok,"T19.7 reject request digest mismatch");
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    issuer,audience,operation,effect,digest,1,"nonce-generation",issued,expires,now,mac);
  check(!ok,"T19.8 reject stale or mismatched generation");
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    issuer,audience,operation,effect,digest,2,"nonce-expired",issued,expires,1200,mac);
  check(!ok,"T19.9 reject expired receipt");
  memcpy(badMac,mac,sizeof(badMac));badMac[0]=badMac[0]=='0'?'1':'0';
  ok=verifyAndConsumeReceipt(db,key,issuer,audience,operation,effect,digest,2,
    issuer,audience,operation,effect,digest,2,"nonce-tampered",issued,expires,now,badMac);
  check(!ok,"T19.10 reject tampered HMAC");
  ok=verifyAndConsumeReceipt(db,"DIFFERENT-TEST-KEY",issuer,audience,operation,effect,digest,2,
    issuer,audience,operation,effect,digest,2,"nonce-wrong-key",issued,expires,now,mac);
  check(!ok,"T19.11 reject receipt signed by unknown key");
  count=-1;
  check(scalarInt(db,"SELECT count(*) FROM receipt_seen",&count)==SQLITE_OK&&count==1,
    "T19.12 only the single valid nonce is consumed; invalid receipts leave no replay-ledger rows");
  check(integrityOk(db),"T19.13 receipt ledger integrity_check=ok");
  sqlite3_close(db);db=0;
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static int childAtomicReceipt(const char *dbPath,const char *readyName,
    const char *goName,const char *nonce,int crashBeforeCommit){
  sqlite3 *db=0;
  HANDLE ready=OpenEventA(EVENT_MODIFY_STATE,FALSE,readyName);
  HANDLE go=OpenEventA(SYNCHRONIZE,FALSE,goName);
  int rc,accepted;
  const char *key="FIXTURE-KEY-B-DO-NOT-USE";
  char canonical[1400],mac[65];
  if(!ready || !go) ExitProcess(141);
  if(!setupVfs()) ExitProcess(142);
  rc=openDb(dbPath,&db);
  if(rc!=SQLITE_OK) ExitProcess(143);
  sqlite3_busy_timeout(db,10000);
  receiptCanonicalV2(canonical,sizeof(canonical),"R1","HMAC-SHA256","key-B",
      "sink://lihuo-test-sink","dispatcher://rana-beta1","op-t21-race","effect-t21-race",
      "sha256:request-T21",4,nonce,3000,3100);
  if(!hmacSha256Hex(key,canonical,mac)) ExitProcess(144);
  SetEvent(ready);
  if(WaitForSingleObject(go,10000)!=WAIT_OBJECT_0) ExitProcess(145);
  rc=execSql(db,"BEGIN IMMEDIATE;");
  if(rc!=SQLITE_OK) ExitProcess(146);
  accepted=verifyReceiptV2(db,"sink://lihuo-test-sink","dispatcher://rana-beta1",
      "op-t21-race","effect-t21-race","sha256:request-T21",4,
      "R1","HMAC-SHA256","key-B","sink://lihuo-test-sink","dispatcher://rana-beta1",
      "op-t21-race","effect-t21-race","sha256:request-T21",4,nonce,3000,3100,3050,mac);
  if(!accepted){execSql(db,"ROLLBACK;");sqlite3_close(db);ExitProcess(10);}
  if(crashBeforeCommit){
    fflush(stdout);
    ExitProcess(88);
  }
  rc=execSql(db,"UPDATE dispatch_task SET state='DONE' WHERE operation_id='op-t21-race' AND state='PENDING';");
  if(rc==SQLITE_OK) rc=execSql(db,"COMMIT;");
  else execSql(db,"ROLLBACK;");
  sqlite3_close(db);
  ExitProcess(rc==SQLITE_OK ? 0 : 147);
  return 148;
}

static int childEffectDelivery(const char *sinkPath,int generation,
    const char *effectId,const char *digest,const char *payload,int crashAfterCommit){
  sqlite3 *db=0;
  char sql[1400];
  int rc,count=-1;
  if(!setupVfs()) ExitProcess(131);
  rc=openDb(sinkPath,&db);
  if(rc!=SQLITE_OK) ExitProcess(132);
  sqlite3_busy_timeout(db,10000);
  rc=execSql(db,"BEGIN IMMEDIATE;");
  if(rc==SQLITE_OK){
    snprintf(sql,sizeof(sql),
      "INSERT OR IGNORE INTO external_effect(effect_id,request_digest,generation,payload) VALUES('%s','%s',%d,'%s');",
      effectId,digest,generation,payload);
    rc=execSql(db,sql);
  }
  if(rc==SQLITE_OK){
    snprintf(sql,sizeof(sql),
      "SELECT count(*) FROM external_effect WHERE effect_id='%s' AND request_digest='%s' AND generation=%d AND payload='%s';",
      effectId,digest,generation,payload);
    rc=scalarInt(db,sql,&count);
  }
  if(rc==SQLITE_OK && count!=1){
    execSql(db,"ROLLBACK;");
    sqlite3_close(db);
    ExitProcess(10);
  }
  if(rc==SQLITE_OK) rc=execSql(db,"COMMIT;");
  else execSql(db,"ROLLBACK;");
  if(rc!=SQLITE_OK) ExitProcess(133);
  sqlite3_close(db);
  if(crashAfterCommit) ExitProcess(79);
  ExitProcess(0);
  return 134;
}

static int childExternalFenceEffect(const char *path, int generation,
    const char *effectId, const char *owner){
  sqlite3 *db=0;
  char sql[1024];
  int rc,changed=-1,current=-1;
  if(!setupVfs()) ExitProcess(126);
  rc=openDb(path,&db);
  if(rc!=SQLITE_OK) ExitProcess(127);
  sqlite3_busy_timeout(db,10000);
  rc=execSql(db,"BEGIN IMMEDIATE;");
  if(rc==SQLITE_OK){
    snprintf(sql,sizeof(sql),
      "UPDATE resource_fence SET max_generation=CASE WHEN max_generation<%d THEN %d ELSE max_generation END WHERE resource_id='resource-1';",
      generation,generation);
    rc=execSql(db,sql);
  }
  if(rc==SQLITE_OK) rc=scalarInt(db,
    "SELECT max_generation FROM resource_fence WHERE resource_id='resource-1'",&current);
  if(rc==SQLITE_OK && current==generation){
    snprintf(sql,sizeof(sql),
      "INSERT OR IGNORE INTO external_effect(effect_id,generation,owner,payload) VALUES('%s',%d,'%s','effect-payload');",
      effectId,generation,owner);
    rc=execSql(db,sql);
    if(rc==SQLITE_OK) rc=scalarInt(db,"SELECT changes()",&changed);
  }else if(rc==SQLITE_OK){
    changed=0;
  }
  if(rc==SQLITE_OK) rc=execSql(db,"COMMIT;");
  else execSql(db,"ROLLBACK;");
  printf("EXTERNAL_FENCE_OWNER=%s; REQUESTED=%d; CURRENT=%d; RC=%d; INSERTED=%d\n",
      owner,generation,current,rc,changed);
  fflush(stdout);
  sqlite3_close(db);
  if(rc!=SQLITE_OK) ExitProcess(128);
  ExitProcess(current<generation ? 129 : (current>generation ? 10 : 0));
  return 130;
}

static int childDispatcherCrashClaim(const char *path, int crashAfterCommit){
  sqlite3 *db=0;
  int rc;
  if(!setupVfs()) ExitProcess(121);
  rc=openDb(path,&db);
  if(rc!=SQLITE_OK) ExitProcess(122);
  rc=execSql(db,"BEGIN IMMEDIATE; UPDATE task_claim SET state='CLAIMED',owner='crash-worker',generation=generation+1,lease_until=100 WHERE task_id='race-task' AND state='PENDING';");
  if(rc!=SQLITE_OK) ExitProcess(123);
  if(crashAfterCommit){
    rc=execSql(db,"COMMIT;");
    if(rc!=SQLITE_OK) ExitProcess(124);
    fflush(stdout);
    ExitProcess(78);
  }
  fflush(stdout);
  ExitProcess(77);
  return 125;
}

static int childDispatcherEffect(const char *path, const char *owner, int generation){
  sqlite3 *db = 0;
  char sql[512];
  int rc, changed = -1;
  if( !setupVfs() ) ExitProcess(117);
  rc = openDb(path, &db);
  if( rc!=SQLITE_OK ) ExitProcess(118);
  snprintf(sql, sizeof(sql),
      "UPDATE task_claim SET effect_count=effect_count+1,state='DONE' "
      "WHERE task_id='race-task' AND owner='%s' AND generation=%d AND state='CLAIMED';",
      owner, generation);
  rc = execSql(db, sql);
  if( rc==SQLITE_OK ) rc = scalarInt(db, "SELECT changes()", &changed);
  printf("CLAIM_EFFECT=%s; GENERATION=%d; RC=%d; CHANGED=%d\n",
      owner, generation, rc, changed);
  fflush(stdout);
  sqlite3_close(db);
  ExitProcess(rc==SQLITE_OK && changed==1 ? 0 : (rc==SQLITE_OK && changed==0 ? 10 : 119));
  return 120;
}

static int childWalWriter(const char *path){
  sqlite3 *db = 0;
  int rc;
  if( !setupVfs() ) ExitProcess(80);
  rc = openDb(path, &db);
  if( rc!=SQLITE_OK ) ExitProcess(81);
  sqlite3_busy_timeout(db, 5000);
  rc = execSql(db, "PRAGMA synchronous=FULL; BEGIN IMMEDIATE; INSERT INTO t VALUES(2); COMMIT;");
  printf("WAL_CHILD_COMMIT_RC=%d; EXTENDED=%d\n", rc, sqlite3_extended_errcode(db));
  fflush(stdout);
  if( sqlite3_close(db)!=SQLITE_OK ) ExitProcess(82);
  ExitProcess(rc==SQLITE_OK ? 0 : 83);
  return 84;
}
static int childWalWriterLock(const char *path, const char *eventName, int value){
  sqlite3 *db = 0;
  HANDLE ready = OpenEventA(EVENT_MODIFY_STATE, FALSE, eventName);
  ULONGLONG start, waited;
  char sql[128];
  int rc;
  if( !ready ) ExitProcess(90);
  if( !setupVfs() ) ExitProcess(91);
  rc = openDb(path, &db);
  if( rc!=SQLITE_OK ) ExitProcess(92);
  sqlite3_busy_timeout(db, 10000);
  SetEvent(ready);
  CloseHandle(ready);
  start = GetTickCount64();
  rc = execSql(db, "BEGIN IMMEDIATE;");
  waited = GetTickCount64() - start;
  if( rc==SQLITE_OK ){
    snprintf(sql, sizeof(sql), "INSERT INTO t VALUES(%d); COMMIT;", value);
    rc = execSql(db, sql);
  }
  printf("WAL_BUSY_WAIT_MS=%llu; VALUE=%d; CHILD_COMMIT_RC=%d; EXTENDED=%d\n",
      (unsigned long long)waited, value, rc, sqlite3_extended_errcode(db));
  fflush(stdout);
  sqlite3_close(db);
  ExitProcess(rc==SQLITE_OK && waited>=200 ? 0 : 93);
  return 94;
}
static int childWalWriterTimeout(const char *path, const char *eventName){
  sqlite3 *db = 0;
  HANDLE ready = OpenEventA(EVENT_MODIFY_STATE, FALSE, eventName);
  ULONGLONG start, waited;
  int rc;
  if( !ready ) ExitProcess(95);
  if( !setupVfs() ) ExitProcess(96);
  rc = openDb(path, &db);
  if( rc!=SQLITE_OK ) ExitProcess(97);
  sqlite3_busy_timeout(db, 300);
  SetEvent(ready);
  CloseHandle(ready);
  start = GetTickCount64();
  rc = execSql(db, "BEGIN IMMEDIATE;");
  waited = GetTickCount64() - start;
  printf("WAL_BUSY_TIMEOUT_WAIT_MS=%llu; RC=%d; EXTENDED=%d\n",
      (unsigned long long)waited, rc, sqlite3_extended_errcode(db));
  fflush(stdout);
  sqlite3_close(db);
  ExitProcess(rc==SQLITE_BUSY && waited>=200 && waited<2000 ? 0 : 98);
  return 99;
}
static int startDispatcherClaim(const char *exe, const char *dbPath,
    const char *readyName, const char *goName, const char *owner,
    PROCESS_INFORMATION *pi){
  char cmd[2048];
  STARTUPINFOA si;
  memset(&si, 0, sizeof(si)); memset(pi, 0, sizeof(*pi)); si.cb = sizeof(si);
  if( snprintf(cmd, sizeof(cmd), "\"%s\" --dispatcher-claim \"%s\" \"%s\" \"%s\" \"%s\"",
      exe, dbPath, readyName, goName, owner)>=(int)sizeof(cmd) ) return 0;
  return CreateProcessA(exe, cmd, 0, 0, TRUE, 0, 0, 0, &si, pi) ? 1 : 0;
}
static int startAtomicReceiptWorker(const char *exe,const char *dbPath,
    const char *readyName,const char *goName,const char *nonce,int crashBeforeCommit,
    PROCESS_INFORMATION *pi){
  char cmd[2400],crash[8];
  STARTUPINFOA si;
  memset(&si,0,sizeof(si));memset(pi,0,sizeof(*pi));si.cb=sizeof(si);
  snprintf(crash,sizeof(crash),"%d",crashBeforeCommit);
  if(snprintf(cmd,sizeof(cmd),"\"%s\" --receipt-atomic \"%s\" \"%s\" \"%s\" \"%s\" %s",
      exe,dbPath,readyName,goName,nonce,crash)>=(int)sizeof(cmd))return 0;
  return CreateProcessA(exe,cmd,0,0,TRUE,0,0,0,&si,pi)?1:0;
}

static int launchEffectDelivery(const char *exe,const char *sinkPath,
    int generation,const char *effectId,const char *digest,const char *payload,
    int crashAfterCommit){
  char cmd[2400],gen[32],crash[8];
  STARTUPINFOA si; PROCESS_INFORMATION pi; DWORD exitCode=99;
  memset(&si,0,sizeof(si));memset(&pi,0,sizeof(pi));si.cb=sizeof(si);
  snprintf(gen,sizeof(gen),"%d",generation);snprintf(crash,sizeof(crash),"%d",crashAfterCommit);
  if(snprintf(cmd,sizeof(cmd),"\"%s\" --effect-delivery \"%s\" %s \"%s\" \"%s\" \"%s\" %s",
      exe,sinkPath,gen,effectId,digest,payload,crash)>=(int)sizeof(cmd)) return -1;
  if(!CreateProcessA(exe,cmd,0,0,TRUE,0,0,0,&si,&pi)) return -2;
  WaitForSingleObject(pi.hProcess,INFINITE);
  GetExitCodeProcess(pi.hProcess,&exitCode);
  CloseHandle(pi.hThread);CloseHandle(pi.hProcess);
  return (int)exitCode;
}

static int launchExternalFenceEffect(const char *exe,const char *dbPath,
    int generation,const char *effectId,const char *owner){
  char cmd[2048],gen[32];
  STARTUPINFOA si; PROCESS_INFORMATION pi; DWORD exitCode=99;
  memset(&si,0,sizeof(si));memset(&pi,0,sizeof(pi));si.cb=sizeof(si);
  snprintf(gen,sizeof(gen),"%d",generation);
  if(snprintf(cmd,sizeof(cmd),"\"%s\" --external-fence-effect \"%s\" %s \"%s\" \"%s\"",
      exe,dbPath,gen,effectId,owner)>=(int)sizeof(cmd)) return -1;
  if(!CreateProcessA(exe,cmd,0,0,TRUE,0,0,0,&si,&pi)) return -2;
  WaitForSingleObject(pi.hProcess,INFINITE);
  GetExitCodeProcess(pi.hProcess,&exitCode);
  CloseHandle(pi.hThread);CloseHandle(pi.hProcess);
  return (int)exitCode;
}

static int launchDispatcherCrashClaim(const char *exe,const char *dbPath,int afterCommit){
  char cmd[2048],phase[8];
  STARTUPINFOA si; PROCESS_INFORMATION pi; DWORD exitCode=99;
  memset(&si,0,sizeof(si)); memset(&pi,0,sizeof(pi)); si.cb=sizeof(si);
  snprintf(phase,sizeof(phase),"%d",afterCommit);
  if(snprintf(cmd,sizeof(cmd),"\"%s\" --dispatcher-crash-claim \"%s\" %s",exe,dbPath,phase)>=(int)sizeof(cmd)) return -1;
  if(!CreateProcessA(exe,cmd,0,0,TRUE,0,0,0,&si,&pi)) return -2;
  WaitForSingleObject(pi.hProcess,INFINITE);
  GetExitCodeProcess(pi.hProcess,&exitCode);
  CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
  return (int)exitCode;
}

static int launchDispatcherEffect(const char *exe, const char *dbPath,
    const char *owner, int generation){
  char cmd[2048], gen[32];
  STARTUPINFOA si; PROCESS_INFORMATION pi; DWORD exitCode=99;
  memset(&si, 0, sizeof(si)); memset(&pi, 0, sizeof(pi)); si.cb=sizeof(si);
  snprintf(gen, sizeof(gen), "%d", generation);
  if( snprintf(cmd, sizeof(cmd), "\"%s\" --dispatcher-effect \"%s\" \"%s\" %s",
      exe, dbPath, owner, gen)>=(int)sizeof(cmd) ) return -1;
  if( !CreateProcessA(exe, cmd, 0, 0, TRUE, 0, 0, 0, &si, &pi) ) return -2;
  WaitForSingleObject(pi.hProcess, INFINITE);
  GetExitCodeProcess(pi.hProcess, &exitCode);
  CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
  return (int)exitCode;
}

static int launchWalWriter(const char *exe, const char *dbPath){
  char cmd[2048];
  STARTUPINFOA si;
  PROCESS_INFORMATION pi;
  DWORD exitCode = 0;
  memset(&si, 0, sizeof(si));
  memset(&pi, 0, sizeof(pi));
  si.cb = sizeof(si);
  if( snprintf(cmd, sizeof(cmd), "\"%s\" --wal-writer \"%s\"", exe, dbPath)>=(int)sizeof(cmd) ) return -1;
  if( !CreateProcessA(exe, cmd, 0, 0, TRUE, 0, 0, 0, &si, &pi) ) return -2;
  WaitForSingleObject(pi.hProcess, INFINITE);
  GetExitCodeProcess(pi.hProcess, &exitCode);
  CloseHandle(pi.hThread);
  CloseHandle(pi.hProcess);
  return (int)exitCode;
}
static int startWalWriterLock(const char *exe, const char *dbPath,
    const char *eventName, int value, PROCESS_INFORMATION *pi){
  char cmd[2048], valueText[32];
  STARTUPINFOA si;
  memset(&si, 0, sizeof(si));
  memset(pi, 0, sizeof(*pi));
  si.cb = sizeof(si);
  snprintf(valueText, sizeof(valueText), "%d", value);
  if( snprintf(cmd, sizeof(cmd), "\"%s\" --wal-writer-lock \"%s\" \"%s\" %s",
      exe, dbPath, eventName, valueText)>=(int)sizeof(cmd) ) return 0;
  return CreateProcessA(exe, cmd, 0, 0, TRUE, 0, 0, 0, &si, pi) ? 1 : 0;
}
static int startWalWriterTimeout(const char *exe, const char *dbPath,
    const char *eventName, PROCESS_INFORMATION *pi){
  char cmd[2048];
  STARTUPINFOA si;
  memset(&si, 0, sizeof(si));
  memset(pi, 0, sizeof(*pi));
  si.cb = sizeof(si);
  if( snprintf(cmd, sizeof(cmd), "\"%s\" --wal-writer-timeout \"%s\" \"%s\"",
      exe, dbPath, eventName)>=(int)sizeof(cmd) ) return 0;
  return CreateProcessA(exe, cmd, 0, 0, TRUE, 0, 0, 0, &si, pi) ? 1 : 0;
}
static void testSynchronousMode(const char *dbPath, const char *mode, int expected, int expectedSyncCount){
  sqlite3 *db = 0;
  char sql[128];
  int rc, actual = -1, count = -1, openCount, flushCount;
  DeleteFileA(dbPath);
  check(prepareDb(dbPath, 1)==SQLITE_OK, "T4.0 prepare DELETE-mode database with baseline row");
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T4.1 open database for synchronous-setting test");
  if( rc!=SQLITE_OK ) return;
  snprintf(sql, sizeof(sql), "PRAGMA synchronous=%s", mode);
  rc = execSql(db, sql);
  check(rc==SQLITE_OK && scalarInt(db, "PRAGMA synchronous", &actual)==SQLITE_OK && actual==expected,
      "T4.2 synchronous setting is active and read back exactly");
  resetProbe();
  rc = execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2); COMMIT;");
  openCount = gNDirOpen;
  flushCount = gNDirFlush;
  check(rc==SQLITE_OK, "T4.3 transaction commits under selected synchronous setting");
  check(openCount==expectedSyncCount && flushCount==expectedSyncCount,
      "T4.4 parent-directory sync count matches the selected synchronous contract");
  printf("SYNC_MODE=%s; READBACK=%d; DIR_OPEN=%d; DIR_FLUSH=%d; COMMIT_RC=%d\n",
      mode, actual, openCount, flushCount, rc);
  fflush(stdout);
  resetProbe();
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T4.5 reopen database after synchronous-mode commit");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T4.6 synchronous-mode database integrity remains ok");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T4.7 committed row remains present after reopen");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath);
}

static void testExtraDeleteSyncFailure(const char *dbPath, int failFlush){
  sqlite3 *db = 0;
  char zJournal[MAX_PATH];
  int rc, count = -1, openCount, flushCount, syncMode = -1;
  DeleteFileA(dbPath);
  snprintf(zJournal, sizeof(zJournal), "%s-journal", dbPath);
  DeleteFileA(zJournal);
  check(prepareDb(dbPath, 1)==SQLITE_OK, "T6.0 prepare DELETE-mode database with baseline row");
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T6.1 open database for EXTRA journal-delete fault test");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db, "PRAGMA synchronous=EXTRA;");
  check(rc==SQLITE_OK && scalarInt(db, "PRAGMA synchronous", &syncMode)==SQLITE_OK && syncMode==3,
      "T6.2 synchronous=EXTRA is active");
  rc = execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2);");
  check(rc==SQLITE_OK, "T6.3 begin transaction and insert second row");
  resetProbe();
  if( failFlush ) gArmFlushFailureAfterFlush = 1;
  else gArmOpenFailureAfterFlush = 1;
  rc = execSql(db, "COMMIT;");
  openCount = gNDirOpen;
  flushCount = gNDirFlush;
  check(rc==SQLITE_IOERR_DIR_FSYNC,
      failFlush ? "T6.4 EXTRA commit reports directory FlushFileBuffers failure on journal deletion"
                : "T6.4 EXTRA commit reports parent-directory open failure on journal deletion");
  check(openCount==2 && flushCount==(failFlush ? 2 : 1),
      "T6.5 first parent sync succeeds and second parent sync is the EXTRA journal-delete sync");
  check(GetFileAttributesA(zJournal)==INVALID_FILE_ATTRIBUTES,
      "T6.6 journal file has been deleted before the EXTRA directory-sync error is returned");
  resetProbe();
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T6.7 reopen database after EXTRA journal-delete sync failure");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T6.8 database integrity remains valid after EXTRA delete-sync failure");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T6.9 committed data remains present after EXTRA journal-delete sync failure");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath); DeleteFileA(zJournal);
}
enum {
  OP_NOT_FOUND = 0,
  OP_APPLIED_MATCH = 1,
  OP_CONFLICT = 2,
  OP_INCOMPLETE = 3
};
static int classifyOperation(sqlite3 *db, const char *opId,
    const char *digest, const char *effectPayload){
  sqlite3_stmt *st = 0;
  int rc, nOp, nMatchingOp, nEffect, nMatchingEffect, result;
  const char *sql =
      "SELECT"
      " (SELECT count(*) FROM operation_log WHERE operation_id=?1),"
      " (SELECT count(*) FROM operation_log WHERE operation_id=?1 AND request_digest=?2 AND outcome='APPLIED'),"
      " (SELECT count(*) FROM effect_log WHERE operation_id=?1),"
      " (SELECT count(*) FROM effect_log WHERE operation_id=?1 AND effect_payload=?3)";
  rc = sqlite3_prepare_v2(db, sql, -1, &st, 0);
  if( rc!=SQLITE_OK ) return OP_INCOMPLETE;
  sqlite3_bind_text(st, 1, opId, -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(st, 2, digest, -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(st, 3, effectPayload, -1, SQLITE_TRANSIENT);
  rc = sqlite3_step(st);
  if( rc!=SQLITE_ROW ){
    sqlite3_finalize(st);
    return OP_INCOMPLETE;
  }
  nOp = sqlite3_column_int(st, 0);
  nMatchingOp = sqlite3_column_int(st, 1);
  nEffect = sqlite3_column_int(st, 2);
  nMatchingEffect = sqlite3_column_int(st, 3);
  sqlite3_finalize(st);
  if( nOp==0 && nEffect==0 ) result = OP_NOT_FOUND;
  else if( nOp>0 && nMatchingOp==0 ) result = OP_CONFLICT;
  else if( nOp==1 && nMatchingOp==1 && nEffect==1 && nMatchingEffect==1 )
    result = OP_APPLIED_MATCH;
  else result = OP_INCOMPLETE;
  return result;
}
static void testReconciliationNegativeStates(const char *dbPath){
  sqlite3 *db = 0;
  int rc;
  DeleteFileA(dbPath);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T11.0 open database for reconciliation negative-state fixtures");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db,
      "CREATE TABLE operation_log(operation_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL, outcome TEXT NOT NULL);"
      "CREATE TABLE effect_log(operation_id TEXT PRIMARY KEY, effect_payload TEXT NOT NULL);"
      "INSERT INTO operation_log VALUES('op-incomplete','sha256:A','APPLIED');"
      "INSERT INTO effect_log VALUES('op-orphan','effect-A');"
      "INSERT INTO operation_log VALUES('op-conflict','sha256:A','APPLIED');"
      "INSERT INTO operation_log VALUES('op-applied','sha256:A','APPLIED');"
      "INSERT INTO effect_log VALUES('op-applied','effect-A');");
  check(rc==SQLITE_OK, "T11.1 seed absent, incomplete, orphan, conflict and applied-state fixtures");
  check(classifyOperation(db, "op-absent", "sha256:A", "effect-A")==OP_NOT_FOUND,
      "T11.2 no operation and no effect classifies NOT_FOUND");
  check(classifyOperation(db, "op-incomplete", "sha256:A", "effect-A")==OP_INCOMPLETE,
      "T11.3 operation without its effect classifies INCOMPLETE, not APPLIED");
  check(classifyOperation(db, "op-orphan", "sha256:A", "effect-A")==OP_INCOMPLETE,
      "T11.4 effect without its operation identity classifies INCOMPLETE, not APPLIED");
  check(classifyOperation(db, "op-conflict", "sha256:B", "effect-A")==OP_CONFLICT,
      "T11.5 same operation identity with different request digest classifies CONFLICT");
  check(classifyOperation(db, "op-applied", "sha256:A", "effect-A")==OP_APPLIED_MATCH,
      "T11.6 matching operation identity, digest and effect classifies APPLIED_MATCH");
  check(classifyOperation(db, "op-applied", "sha256:A", "effect-B")==OP_INCOMPLETE,
      "T11.7 matching operation but mismatched effect payload classifies INCOMPLETE");
  sqlite3_close(db);
  DeleteFileA(dbPath);
}

static void testOutboxInboxIdempotency(const char *senderPath){
  sqlite3 *sender = 0, *receiver = 0;
  char receiverPath[MAX_PATH];
  int rc, count = -1;
  snprintf(receiverPath, sizeof(receiverPath), "%s-receiver", senderPath);
  DeleteFileA(senderPath); DeleteFileA(receiverPath);
  rc = openDb(senderPath, &sender);
  check(rc==SQLITE_OK, "T12.0 open sender database for outbox/inbox test");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(sender,
      "CREATE TABLE operation_log(operation_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL, outcome TEXT NOT NULL);"
      "CREATE TABLE outbox(message_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL, payload TEXT NOT NULL, delivery_state TEXT NOT NULL);"
      "CREATE TABLE ack_receipt(message_id TEXT NOT NULL, request_digest TEXT NOT NULL, ack_status TEXT NOT NULL, PRIMARY KEY(message_id,request_digest));"
      "INSERT INTO operation_log VALUES('op-outbox-1','sha256:outbox-A','PENDING');"
      "INSERT INTO outbox VALUES('msg-outbox-1','sha256:outbox-A','remote-effect-A','PENDING');");
  check(rc==SQLITE_OK, "T12.1 sender operation and outbox message are persisted together");
  rc = openDb(receiverPath, &receiver);
  check(rc==SQLITE_OK, "T12.2 open independent receiver database");
  if( rc!=SQLITE_OK ) goto cleanup;
  rc = execSql(receiver,
      "CREATE TABLE inbox(message_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL, received_payload TEXT NOT NULL);"
      "CREATE TABLE receiver_effect(message_id TEXT PRIMARY KEY, effect_payload TEXT NOT NULL);"
      "CREATE TABLE ack_log(message_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL, ack_status TEXT NOT NULL);");
  check(rc==SQLITE_OK, "T12.3 receiver inbox and effect tables created");
  /* First delivery is accepted and committed by receiver. Simulate lost ACK:
  ** sender is not updated and the process boundary is crossed. */
  rc = execSql(receiver,
      "BEGIN IMMEDIATE;"
      "INSERT OR IGNORE INTO inbox VALUES('msg-outbox-1','sha256:outbox-A','remote-effect-A');"
      "INSERT OR IGNORE INTO receiver_effect VALUES('msg-outbox-1','remote-effect-A');"
      "INSERT OR IGNORE INTO ack_log VALUES('msg-outbox-1','sha256:outbox-A','ACCEPTED');"
      "COMMIT;");
  check(rc==SQLITE_OK, "T12.4 receiver atomically records inbox message and effect");
  sqlite3_close(sender); sender = 0;
  sqlite3_close(receiver); receiver = 0;
  rc = openDb(senderPath, &sender);
  check(rc==SQLITE_OK, "T12.5 reopen sender after simulated lost acknowledgement");
  rc = openDb(receiverPath, &receiver);
  check(rc==SQLITE_OK, "T12.6 reopen receiver before redelivery");
  if( rc!=SQLITE_OK ) goto cleanup;
  count = -1;
  check(scalarInt(sender,
      "SELECT count(*) FROM outbox WHERE message_id='msg-outbox-1' AND delivery_state='PENDING'",
      &count)==SQLITE_OK && count==1,
      "T12.7 sender retains pending outbox message because ACK was lost");
  /* Redelivery uses the same message ID and digest. Receiver uniqueness
  ** makes the repeated delivery idempotent. */
  rc = execSql(receiver,
      "BEGIN IMMEDIATE;"
      "INSERT OR IGNORE INTO inbox VALUES('msg-outbox-1','sha256:outbox-A','remote-effect-A');"
      "INSERT OR IGNORE INTO receiver_effect VALUES('msg-outbox-1','remote-effect-A');"
      "COMMIT;");
  check(rc==SQLITE_OK, "T12.8 receiver accepts same-ID/same-digest redelivery idempotently");
  count = -1;
  check(scalarInt(receiver, "SELECT count(*) FROM inbox WHERE message_id='msg-outbox-1'", &count)==SQLITE_OK && count==1,
      "T12.9 redelivery leaves exactly one receiver inbox record");
  count = -1;
  check(scalarInt(receiver, "SELECT count(*) FROM receiver_effect WHERE message_id='msg-outbox-1'", &count)==SQLITE_OK && count==1,
      "T12.10 redelivery leaves exactly one receiver effect");
  count = -1;
  check(scalarInt(receiver,
      "SELECT count(*) FROM inbox WHERE message_id='msg-outbox-1' AND request_digest='sha256:outbox-B'",
      &count)==SQLITE_OK && count==0,
      "T12.11 same message ID with different digest is detected as conflict");
  /* Only a durable receiver acknowledgement bound to this exact message
  ** ID and digest permits the sender to mark the outbox row delivered. */
  count = -1;
  check(scalarInt(receiver,
      "SELECT count(*) FROM ack_log WHERE message_id='msg-outbox-1' AND request_digest='sha256:outbox-A' AND ack_status='ACCEPTED'",
      &count)==SQLITE_OK && count==1,
      "T12.12 receiver has a durable acknowledgement bound to the exact message ID and digest");
  /* Simulate transport delivery: first validate the exact receiver ACK, then
  ** persist that observed tuple in the sender database. */
  count = -1;
  rc = scalarInt(receiver,
      "SELECT count(*) FROM ack_log WHERE message_id='msg-outbox-1' AND request_digest='sha256:outbox-A' AND ack_status='ACCEPTED'",
      &count);
  check(rc==SQLITE_OK && count==1, "T12.13 exact receiver acknowledgement is available for transport");
  if( rc!=SQLITE_OK || count!=1 ) rc = SQLITE_ABORT;
  check(rc==SQLITE_OK, "T12.14 receiver ACK identity and digest are validated before transport receipt");
  /* A stale/wrong-digest ACK must not release the outbox item. */
  rc = execSql(sender,
      "INSERT OR IGNORE INTO ack_receipt VALUES('msg-outbox-1','sha256:outbox-STALE','ACCEPTED');"
      "UPDATE outbox SET delivery_state='DELIVERED' "
      "WHERE message_id='msg-outbox-1' AND request_digest='sha256:outbox-A' "
      "AND EXISTS(SELECT 1 FROM ack_receipt WHERE message_id='msg-outbox-1' AND request_digest='sha256:outbox-A' AND ack_status='ACCEPTED');");
  check(rc==SQLITE_OK, "T12.15 stale ACK probe executes without database error");
  count = -1;
  check(scalarInt(sender, "SELECT count(*) FROM outbox WHERE message_id='msg-outbox-1' AND delivery_state='PENDING'", &count)==SQLITE_OK && count==1,
      "T12.16 stale or wrong-digest ACK cannot release the pending outbox item");
  rc = execSql(sender,
      "INSERT OR IGNORE INTO ack_receipt VALUES('msg-outbox-1','sha256:outbox-A','ACCEPTED');");
  check(rc==SQLITE_OK, "T12.17 exact ACK receipt is persisted");
  sqlite3_close(sender); sender = 0;
  rc = openDb(senderPath, &sender);
  check(rc==SQLITE_OK, "T12.18 sender reopens after ACK receipt persistence before outbox state update");
  rc = execSql(sender,
      "UPDATE outbox SET delivery_state='DELIVERED' "
      "WHERE message_id='msg-outbox-1' AND request_digest='sha256:outbox-A' "
      "AND EXISTS(SELECT 1 FROM operation_log WHERE operation_id='op-outbox-1' AND request_digest='sha256:outbox-A') "
      "AND EXISTS(SELECT 1 FROM ack_receipt WHERE message_id='msg-outbox-1' AND request_digest='sha256:outbox-A' AND ack_status='ACCEPTED');");
  check(rc==SQLITE_OK, "T12.19 sender marks delivery only when operation and exact durable ACK receipt match");
  count = -1;
  check(scalarInt(sender,
      "SELECT count(*) FROM outbox WHERE message_id='msg-outbox-1' AND delivery_state='DELIVERED'",
      &count)==SQLITE_OK && count==1,
      "T12.20 sender outbox records delivered state exactly once");
  check(integrityOk(sender) && integrityOk(receiver), "T12.21 sender and receiver databases both pass integrity_check");
cleanup:
  if( sender ) sqlite3_close(sender);
  if( receiver ) sqlite3_close(receiver);
  DeleteFileA(senderPath); DeleteFileA(receiverPath);
}

static void testReceiverAckAmbiguousCommit(const char *dbPath){
  sqlite3 *db = 0;
  char zJournal[MAX_PATH];
  int rc, count = -1, syncMode = -1;
  DeleteFileA(dbPath);
  snprintf(zJournal, sizeof(zJournal), "%s-journal", dbPath);
  DeleteFileA(zJournal);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T14.0 open receiver database for ambiguous ACK commit test");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db,
      "PRAGMA journal_mode=DELETE; PRAGMA synchronous=EXTRA;"
      "CREATE TABLE inbox(message_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL, payload TEXT NOT NULL);"
      "CREATE TABLE receiver_effect(message_id TEXT PRIMARY KEY, effect_payload TEXT NOT NULL);"
      "CREATE TABLE ack_log(message_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL, ack_status TEXT NOT NULL);");
  check(rc==SQLITE_OK && scalarInt(db, "PRAGMA synchronous", &syncMode)==SQLITE_OK && syncMode==3,
      "T14.1 receiver inbox/effect/ACK schema created under synchronous=EXTRA");
  resetProbe();
  rc = execSql(db,
      "BEGIN IMMEDIATE;"
      "INSERT INTO inbox VALUES('msg-ambiguous-1','sha256:receiver-A','payload-A');"
      "INSERT INTO receiver_effect VALUES('msg-ambiguous-1','effect-A');"
      "INSERT INTO ack_log VALUES('msg-ambiguous-1','sha256:receiver-A','ACCEPTED');");
  check(rc==SQLITE_OK, "T14.2 receiver stages inbox, effect and ACK in one transaction");
  gArmFlushFailureAfterFlush = 1;
  rc = execSql(db, "COMMIT;");
  check(rc==SQLITE_IOERR_DIR_FSYNC,
      "T14.3 receiver COMMIT returns injected SQLITE_IOERR_DIR_FSYNC at EXTRA post-delete directory flush");
  check(gNDirOpen==2 && gNDirFlush==2,
      "T14.4 receiver fault is the second directory flush in EXTRA commit path");
  resetProbe();
  sqlite3_close(db); db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T14.5 reopen receiver before deciding whether ACK may be emitted or transaction retried");
  if( rc!=SQLITE_OK ) goto cleanup;
  check(integrityOk(db), "T14.6 receiver database integrity_check passes after ambiguous COMMIT");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM inbox WHERE message_id='msg-ambiguous-1' AND request_digest='sha256:receiver-A'", &count)==SQLITE_OK && count==1,
      "T14.7 reconciliation finds exact inbox identity and request digest");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM receiver_effect WHERE message_id='msg-ambiguous-1' AND effect_payload='effect-A'", &count)==SQLITE_OK && count==1,
      "T14.8 reconciliation finds exactly one matching receiver effect");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM ack_log WHERE message_id='msg-ambiguous-1' AND request_digest='sha256:receiver-A' AND ack_status='ACCEPTED'", &count)==SQLITE_OK && count==1,
      "T14.9 reconciliation finds exactly one durable ACK bound to the committed inbox identity");
  /* Re-delivery after ambiguous COMMIT is safe only when the receiver's
  ** authoritative records agree on the same ID and digest. */
  rc = execSql(db,
      "BEGIN IMMEDIATE;"
      "INSERT OR IGNORE INTO inbox VALUES('msg-ambiguous-1','sha256:receiver-A','payload-A');"
      "INSERT OR IGNORE INTO receiver_effect VALUES('msg-ambiguous-1','effect-A');"
      "INSERT OR IGNORE INTO ack_log VALUES('msg-ambiguous-1','sha256:receiver-A','ACCEPTED');"
      "COMMIT;");
  check(rc==SQLITE_OK, "T14.10 same-ID/same-digest redelivery reconciles idempotently");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM inbox WHERE message_id='msg-ambiguous-1'", &count)==SQLITE_OK && count==1,
      "T14.11 ambiguous-COMMIT retry does not duplicate inbox");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM receiver_effect WHERE message_id='msg-ambiguous-1'", &count)==SQLITE_OK && count==1,
      "T14.12 ambiguous-COMMIT retry does not duplicate effect");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM ack_log WHERE message_id='msg-ambiguous-1'", &count)==SQLITE_OK && count==1,
      "T14.13 ambiguous-COMMIT retry does not duplicate ACK");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM inbox WHERE message_id='msg-ambiguous-1' AND request_digest='sha256:receiver-B'", &count)==SQLITE_OK && count==0,
      "T14.14 same message ID with different digest is not accepted as the original operation");
  check(integrityOk(db), "T14.15 final receiver database integrity_check=ok");
cleanup:
  if( db ) sqlite3_close(db);
  DeleteFileA(dbPath);
  DeleteFileA(zJournal);
}

static void testDispatcherClaimFencing(const char *dbPath){
  sqlite3 *dbA = 0, *dbB = 0;
  int rc, changes = -1, count = -1;
  DeleteFileA(dbPath);
  rc = openDb(dbPath, &dbA);
  check(rc==SQLITE_OK, "T13.0 open dispatcher claim database");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(dbA,
      "PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;"
      "CREATE TABLE task_claim("
      " task_id TEXT PRIMARY KEY, state TEXT NOT NULL,"
      " owner TEXT, generation INTEGER NOT NULL, lease_until INTEGER NOT NULL,"
      " effect_count INTEGER NOT NULL DEFAULT 0);"
      "INSERT INTO task_claim(task_id,state,owner,generation,lease_until,effect_count)"
      " VALUES('task-1','PENDING',NULL,0,0,0);");
  check(rc==SQLITE_OK, "T13.1 create task claim with monotonically increasing fencing generation");
  rc = openDb(dbPath, &dbB);
  check(rc==SQLITE_OK, "T13.2 open independent second dispatcher connection");
  if( rc!=SQLITE_OK ) goto cleanup;
  rc = execSql(dbA,
      "BEGIN IMMEDIATE;"
      "UPDATE task_claim SET state='CLAIMED',owner='worker-A',generation=generation+1,lease_until=100 "
      "WHERE task_id='task-1' AND (state='PENDING' OR lease_until<=50);"
      "COMMIT;");
  check(rc==SQLITE_OK, "T13.3 dispatcher A atomically claims pending task");
  changes = -1;
  check(scalarInt(dbA, "SELECT changes()", &changes)==SQLITE_OK && changes==1,
      "T13.4 dispatcher A is the only initial successful claimant");
  rc = execSql(dbB,
      "BEGIN IMMEDIATE;"
      "UPDATE task_claim SET state='CLAIMED',owner='worker-B',generation=generation+1,lease_until=150 "
      "WHERE task_id='task-1' AND (state='PENDING' OR lease_until<=50);"
      "COMMIT;");
  check(rc==SQLITE_OK, "T13.5 dispatcher B evaluates claim while A lease is live");
  changes = -1;
  check(scalarInt(dbB, "SELECT changes()", &changes)==SQLITE_OK && changes==0,
      "T13.6 second dispatcher cannot claim a task with an unexpired lease");
  /* Lease expiry permits a new generation; the old worker is now fenced. */
  rc = execSql(dbB,
      "BEGIN IMMEDIATE;"
      "UPDATE task_claim SET state='CLAIMED',owner='worker-B',generation=generation+1,lease_until=200 "
      "WHERE task_id='task-1' AND lease_until<=101;"
      "COMMIT;");
  check(rc==SQLITE_OK, "T13.7 dispatcher B claims after lease expiry with a new generation");
  changes = -1;
  check(scalarInt(dbB, "SELECT changes()", &changes)==SQLITE_OK && changes==1,
      "T13.8 lease expiry permits exactly one successor claim");
  count = -1;
  check(scalarInt(dbB,
      "SELECT generation FROM task_claim WHERE task_id='task-1' AND owner='worker-B' AND generation=2",
      &count)==SQLITE_OK && count==2,
      "T13.9 successor claim increments fencing generation to two");
  rc = execSql(dbA,
      "UPDATE task_claim SET effect_count=effect_count+1,state='DONE' "
      "WHERE task_id='task-1' AND owner='worker-A' AND generation=1;");
  check(rc==SQLITE_OK, "T13.10 stale worker conditional effect attempt executes");
  changes = -1;
  check(scalarInt(dbA, "SELECT changes()", &changes)==SQLITE_OK && changes==0,
      "T13.11 stale worker A is fenced and cannot commit an effect after successor claim");
  rc = execSql(dbB,
      "UPDATE task_claim SET effect_count=effect_count+1,state='DONE' "
      "WHERE task_id='task-1' AND owner='worker-B' AND generation=2;");
  check(rc==SQLITE_OK, "T13.12 current worker B applies effect under current fencing generation");
  count = -1;
  check(scalarInt(dbB,
      "SELECT effect_count FROM task_claim WHERE task_id='task-1' AND owner='worker-B' AND generation=2 AND state='DONE'",
      &count)==SQLITE_OK && count==1,
      "T13.13 exactly one effect is committed by the current claim holder");
  check(integrityOk(dbA) && integrityOk(dbB), "T13.14 dispatcher claim database integrity_check=ok");
cleanup:
  if( dbA ) sqlite3_close(dbA);
  if( dbB ) sqlite3_close(dbB);
  DeleteFileA(dbPath);
  {
    char zWal[MAX_PATH], zShm[MAX_PATH];
    snprintf(zWal, sizeof(zWal), "%s-wal", dbPath);
    snprintf(zShm, sizeof(zShm), "%s-shm", dbPath);
    DeleteFileA(zWal); DeleteFileA(zShm);
  }
}

static void testDispatcherMultiProcessRace(const char *exe, const char *dbPath){
  enum { NRACE=12 };
  sqlite3 *db=0;
  char readyName[2][160], goName[160], zWal[MAX_PATH], zShm[MAX_PATH];
  HANDLE ready[2]; HANDLE go=0;
  PROCESS_INFORMATION pi[2];
  DWORD waits[2], exits[2];
  int round, i, rc, changed, count, started[2];
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);
  snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  for(round=0; round<NRACE; round++){
    DeleteFileA(dbPath); DeleteFileA(zWal); DeleteFileA(zShm);
    rc=openDb(dbPath,&db);
    check(rc==SQLITE_OK,"T15.0 open database for process-level claim race");
    if(rc!=SQLITE_OK) return;
    rc=execSql(db,
      "PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;"
      "CREATE TABLE task_claim(task_id TEXT PRIMARY KEY,state TEXT NOT NULL,"
      "owner TEXT,generation INTEGER NOT NULL,lease_until INTEGER NOT NULL,"
      "effect_count INTEGER NOT NULL DEFAULT 0);"
      "INSERT INTO task_claim VALUES('race-task','PENDING',NULL,0,0,0);");
    check(rc==SQLITE_OK,"T15.1 initialize one pending task for two independent worker processes");
    if(rc!=SQLITE_OK){sqlite3_close(db);return;}
    snprintf(goName,sizeof(goName),"Local\\RANACE_CLAIM_GO_%lu_%d",GetCurrentProcessId(),round);
    go=CreateEventA(0,TRUE,FALSE,goName);
    check(go!=0,"T15.2 create shared process race release barrier");
    for(i=0;i<2;i++){
      snprintf(readyName[i],sizeof(readyName[i]),"Local\\RANACE_CLAIM_READY_%lu_%d_%d",GetCurrentProcessId(),round,i);
      ready[i]=CreateEventA(0,TRUE,FALSE,readyName[i]);
      started[i]=(ready[i] && go) ? startDispatcherClaim(exe,dbPath,readyName[i],goName,i==0?"worker-A":"worker-B",&pi[i]) : 0;
      check(ready[i]!=0 && started[i]==1,"T15.3 launch independent dispatcher worker process");
    }
    for(i=0;i<2;i++){
      waits[i]=started[i] ? WaitForSingleObject(ready[i],10000) : WAIT_FAILED;
      check(waits[i]==WAIT_OBJECT_0,"T15.4 both worker processes are ready before simultaneous release");
    }
    if(go) SetEvent(go);
    for(i=0;i<2;i++){
      exits[i]=99;
      if(started[i]){
        WaitForSingleObject(pi[i].hProcess,INFINITE);
        GetExitCodeProcess(pi[i].hProcess,&exits[i]);
        CloseHandle(pi[i].hThread); CloseHandle(pi[i].hProcess);
      }
      check(exits[i]==0 || exits[i]==10,"T15.5 worker process returns exactly one success or one conditional no-claim");
    }
    check((exits[0]==0 && exits[1]==10)||(exits[0]==10 && exits[1]==0),
      "T15.6 exactly one of two simultaneous dispatcher processes wins the claim");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM task_claim WHERE task_id='race-task' AND state='CLAIMED' AND generation=1 AND owner IN ('worker-A','worker-B')",&count)==SQLITE_OK && count==1,
      "T15.7 persisted claim has one owner and exactly generation one");
    count=-1;
    check(scalarInt(db,"SELECT effect_count FROM task_claim WHERE task_id='race-task'",&count)==SQLITE_OK && count==0,
      "T15.8 claim acquisition itself produces no task effect");
    sqlite3_close(db); db=0;
    rc=openDb(dbPath,&db);
    check(rc==SQLITE_OK && db!=0,"T15.9 reopen claim database after both worker processes exit");
    if(db){
      char owner[32]="";
      sqlite3_stmt *st=0;
      rc=sqlite3_prepare_v2(db,"SELECT owner FROM task_claim WHERE task_id='race-task'",-1,&st,0);
      if(rc==SQLITE_OK && sqlite3_step(st)==SQLITE_ROW) snprintf(owner,sizeof(owner),"%s",sqlite3_column_text(st,0));
      if(st) sqlite3_finalize(st);
      if(owner[0]){
        const char *stale=!strcmp(owner,"worker-A")?"worker-B":"worker-A";
        check(launchDispatcherEffect(exe,dbPath,stale,1)==10,
          "T15.10 independent stale/losing worker process is fenced from applying an effect");
        check(launchDispatcherEffect(exe,dbPath,owner,1)==0,
          "T15.11 winning worker process applies one effect under exact generation and owner");
      }else{
        check(0,"T15.10 persisted claim owner is readable for process-level fencing");
        check(0,"T15.11 winner process effect is not attempted without owner evidence");
      }
      count=-1;
      check(scalarInt(db,"SELECT effect_count FROM task_claim WHERE task_id='race-task' AND state='DONE' AND generation=1",&count)==SQLITE_OK && count==1,
        "T15.12 exactly one effect remains after loser rejection and winner commit");
      check(integrityOk(db),"T15.13 process-race database integrity_check=ok");
      sqlite3_close(db); db=0;
    }
    if(go) CloseHandle(go);
    for(i=0;i<2;i++) if(ready[i]) CloseHandle(ready[i]);
    DeleteFileA(dbPath); DeleteFileA(zWal); DeleteFileA(zShm);
  }
  printf("T15_PROCESS_RACE_ROUNDS=%d\n",NRACE); fflush(stdout);
}

static void testDispatcherCrashWindows(const char *exe,const char *dbPath){
  sqlite3 *db=0;
  int rc,count=-1,childExit;
  char zWal[MAX_PATH],zShm[MAX_PATH];
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);
  snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T16.0 open database for pre-COMMIT worker crash");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,"PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;"
    "CREATE TABLE task_claim(task_id TEXT PRIMARY KEY,state TEXT NOT NULL,owner TEXT,"
    "generation INTEGER NOT NULL,lease_until INTEGER NOT NULL,effect_count INTEGER NOT NULL DEFAULT 0);"
    "INSERT INTO task_claim VALUES('race-task','PENDING',NULL,0,0,0);");
  check(rc==SQLITE_OK,"T16.1 initialize pending task before crash-window tests");
  sqlite3_close(db);db=0;
  childExit=launchDispatcherCrashClaim(exe,dbPath,0);
  check(childExit==77,"T16.2 worker process exits without SQLite close before claim COMMIT");
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T16.3 reopen database after pre-COMMIT process termination");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM task_claim WHERE task_id='race-task' AND state='PENDING' AND owner IS NULL AND generation=0",&count)==SQLITE_OK&&count==1,
      "T16.4 uncommitted claim is absent after crash recovery");
    check(integrityOk(db),"T16.5 pre-COMMIT crash database integrity_check=ok");
    sqlite3_close(db);db=0;
  }
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T16.6 open fresh database for post-COMMIT/pre-report crash");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,"PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;"
    "CREATE TABLE task_claim(task_id TEXT PRIMARY KEY,state TEXT NOT NULL,owner TEXT,"
    "generation INTEGER NOT NULL,lease_until INTEGER NOT NULL,effect_count INTEGER NOT NULL DEFAULT 0);"
    "INSERT INTO task_claim VALUES('race-task','PENDING',NULL,0,0,0);");
  check(rc==SQLITE_OK,"T16.7 initialize second pending task");
  sqlite3_close(db);db=0;
  childExit=launchDispatcherCrashClaim(exe,dbPath,1);
  check(childExit==78,"T16.8 worker commits claim then terminates before success reporting");
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T16.9 reopen database after post-COMMIT worker termination");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM task_claim WHERE task_id='race-task' AND state='CLAIMED' AND owner='crash-worker' AND generation=1",&count)==SQLITE_OK&&count==1,
      "T16.10 recovery derives committed claim from persisted owner and generation, not missing ACK");
    rc=execSql(db,"UPDATE task_claim SET lease_until=0 WHERE task_id='race-task' AND owner='crash-worker' AND generation=1;");
    check(rc==SQLITE_OK,"T16.11 simulate lease expiry after crash and recovery");
    rc=execSql(db,"BEGIN IMMEDIATE; UPDATE task_claim SET state='CLAIMED',owner='successor',generation=generation+1,lease_until=200 WHERE task_id='race-task' AND lease_until<=0; COMMIT;");
    check(rc==SQLITE_OK,"T16.12 successor atomically claims expired task at generation two");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM task_claim WHERE task_id='race-task' AND owner='successor' AND generation=2",&count)==SQLITE_OK&&count==1,
      "T16.13 successor generation is persisted after recovery");
    sqlite3_close(db);db=0;
    check(launchDispatcherEffect(exe,dbPath,"crash-worker",1)==10,
      "T16.14 crashed original worker is fenced after successor claim");
    check(launchDispatcherEffect(exe,dbPath,"successor",2)==0,
      "T16.15 successor process commits effect under generation two");
    rc=openDb(dbPath,&db);
    check(rc==SQLITE_OK,"T16.16 reopen database after crash-recovery fencing");
    if(rc==SQLITE_OK){
      count=-1;
      check(scalarInt(db,"SELECT effect_count FROM task_claim WHERE task_id='race-task' AND state='DONE' AND owner='successor' AND generation=2",&count)==SQLITE_OK&&count==1,
        "T16.17 exactly one successor effect exists after recovered claim");
      check(integrityOk(db),"T16.18 post-recovery claim database integrity_check=ok");
      sqlite3_close(db);db=0;
    }
  }
  if(db)sqlite3_close(db);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static void testExternalEffectSinkFencing(const char *exe,const char *dbPath){
  sqlite3 *db=0;
  int rc,count=-1;
  char zWal[MAX_PATH],zShm[MAX_PATH];
  snprintf(zWal,sizeof(zWal),"%s-wal",dbPath);
  snprintf(zShm,sizeof(zShm),"%s-shm",dbPath);
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T17.0 open independent external effect-sink database");
  if(rc!=SQLITE_OK)return;
  rc=execSql(db,
    "PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;"
    "CREATE TABLE resource_fence(resource_id TEXT PRIMARY KEY,max_generation INTEGER NOT NULL);"
    "CREATE TABLE external_effect(effect_id TEXT PRIMARY KEY,generation INTEGER NOT NULL,owner TEXT NOT NULL,payload TEXT NOT NULL);"
    "INSERT INTO resource_fence VALUES('resource-1',0);");
  check(rc==SQLITE_OK,"T17.1 initialize independent sink-side monotonic fencing watermark");
  sqlite3_close(db);db=0;
  check(launchExternalFenceEffect(exe,dbPath,2,"operation-1","successor")==0,
    "T17.2 successor generation two registers fence and commits effect at independent sink");
  check(launchExternalFenceEffect(exe,dbPath,1,"operation-1","stale-worker")==10,
    "T17.3 external sink rejects stale generation one after generation two is registered");
  check(launchExternalFenceEffect(exe,dbPath,2,"operation-1","successor-retry")==0,
    "T17.4 same-generation duplicate operation is accepted idempotently");
  rc=openDb(dbPath,&db);
  check(rc==SQLITE_OK,"T17.5 reopen independent effect sink after separate worker processes");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(db,"SELECT max_generation FROM resource_fence WHERE resource_id='resource-1'",&count)==SQLITE_OK&&count==2,
      "T17.6 sink watermark remains monotonic at generation two");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM external_effect WHERE effect_id='operation-1' AND generation=2 AND owner='successor'",&count)==SQLITE_OK&&count==1,
      "T17.7 only successor's generation-two effect is persisted");
    count=-1;
    check(scalarInt(db,"SELECT count(*) FROM external_effect WHERE effect_id='operation-1'",&count)==SQLITE_OK&&count==1,
      "T17.8 duplicate operation key does not create a second external effect");
    check(integrityOk(db),"T17.9 independent external effect-sink integrity_check=ok");
    sqlite3_close(db);db=0;
  }
  DeleteFileA(dbPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static void testEffectCommitReceiptRecovery(const char *exe,const char *sinkPath){
  sqlite3 *sink=0,*dispatch=0;
  char dispatchPath[MAX_PATH],zWal[MAX_PATH],zShm[MAX_PATH];
  int rc,count=-1;
  snprintf(dispatchPath,sizeof(dispatchPath),"%s-dispatch",sinkPath);
  snprintf(zWal,sizeof(zWal),"%s-wal",sinkPath);
  snprintf(zShm,sizeof(zShm),"%s-shm",sinkPath);
  DeleteFileA(sinkPath);DeleteFileA(dispatchPath);DeleteFileA(zWal);DeleteFileA(zShm);
  rc=openDb(sinkPath,&sink);
  check(rc==SQLITE_OK,"T18.0 open independent effect sink for lost completion receipt test");
  if(rc!=SQLITE_OK)return;
  rc=execSql(sink,"PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;"
    "CREATE TABLE external_effect(effect_id TEXT PRIMARY KEY,request_digest TEXT NOT NULL,generation INTEGER NOT NULL,payload TEXT NOT NULL);");
  check(rc==SQLITE_OK,"T18.1 create sink idempotency receipt table");
  sqlite3_close(sink);sink=0;
  rc=openDb(dispatchPath,&dispatch);
  check(rc==SQLITE_OK,"T18.2 open independent Dispatcher completion database");
  if(rc!=SQLITE_OK)return;
  rc=execSql(dispatch,
    "CREATE TABLE dispatch_task(operation_id TEXT PRIMARY KEY,state TEXT NOT NULL,effect_id TEXT NOT NULL,request_digest TEXT NOT NULL);"
    "INSERT INTO dispatch_task VALUES('op-1','PENDING','effect-1','sha256:payload-A');");
  check(rc==SQLITE_OK,"T18.3 persist pending Dispatcher operation before remote effect");
  sqlite3_close(dispatch);dispatch=0;
  check(launchEffectDelivery(exe,sinkPath,2,"effect-1","sha256:payload-A","payload-A",1)==79,
    "T18.4 sink effect COMMIT succeeds then worker terminates before Dispatcher completion receipt");
  rc=openDb(sinkPath,&sink);
  check(rc==SQLITE_OK,"T18.5 reopen sink after lost worker response");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(sink,"SELECT count(*) FROM external_effect WHERE effect_id='effect-1' AND request_digest='sha256:payload-A' AND generation=2 AND payload='payload-A'",&count)==SQLITE_OK&&count==1,
      "T18.6 committed sink receipt is recoverable after worker response loss");
    sqlite3_close(sink);sink=0;
  }
  rc=openDb(dispatchPath,&dispatch);
  check(rc==SQLITE_OK,"T18.7 reopen Dispatcher database while completion remains pending");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(dispatch,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-1' AND state='PENDING'",&count)==SQLITE_OK&&count==1,
      "T18.8 Dispatcher remains pending because completion receipt was not received");
    sqlite3_close(dispatch);dispatch=0;
  }
  check(launchEffectDelivery(exe,sinkPath,2,"effect-1","sha256:payload-A","payload-A",0)==0,
    "T18.9 retry returns success from exact existing sink receipt without duplicating effect");
  check(launchEffectDelivery(exe,sinkPath,2,"effect-1","sha256:payload-A","payload-B",0)==10,
    "T18.10 same effect ID with conflicting payload is rejected");
  rc=openDb(sinkPath,&sink);
  check(rc==SQLITE_OK,"T18.11 reopen sink for receipt validation");
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(sink,"SELECT count(*) FROM external_effect WHERE effect_id='effect-1' AND request_digest='sha256:payload-A' AND generation=2 AND payload='payload-A'",&count)==SQLITE_OK&&count==1,
      "T18.12 exact sink receipt identity, digest and payload validated before local completion");
    sqlite3_close(sink);sink=0;
  }
  rc=openDb(dispatchPath,&dispatch);
  check(rc==SQLITE_OK,"T18.13 reopen Dispatcher before receipt-based completion");
  if(rc==SQLITE_OK){
    rc=execSql(dispatch,"UPDATE dispatch_task SET state='DONE' WHERE operation_id='op-1' AND effect_id='effect-1' AND request_digest='sha256:payload-A' AND state='PENDING';");
    check(rc==SQLITE_OK,"T18.14 Dispatcher records completion only after exact sink receipt validation");
    count=-1;
    check(scalarInt(dispatch,"SELECT count(*) FROM dispatch_task WHERE operation_id='op-1' AND state='DONE'",&count)==SQLITE_OK&&count==1,
      "T18.15 recovered operation reaches DONE exactly once");
    check(integrityOk(dispatch),"T18.16 Dispatcher completion database integrity_check=ok");
    sqlite3_close(dispatch);dispatch=0;
  }
  rc=openDb(sinkPath,&sink);
  if(rc==SQLITE_OK){
    count=-1;
    check(scalarInt(sink,"SELECT count(*) FROM external_effect WHERE effect_id='effect-1'",&count)==SQLITE_OK&&count==1,
      "T18.17 sink effect remains exactly once after retry and receipt reconciliation");
    check(integrityOk(sink),"T18.18 sink database integrity_check=ok");
    sqlite3_close(sink);sink=0;
  }
  DeleteFileA(sinkPath);DeleteFileA(dispatchPath);DeleteFileA(zWal);DeleteFileA(zShm);
}

static void testIdempotentReconciliation(const char *dbPath){
  sqlite3 *db = 0;
  char zJournal[MAX_PATH];
  int rc, count = -1, syncMode = -1;
  const char *opId = "op-ranace-20261224-0001";
  const char *digest = "sha256:request-payload-A";
  const char *conflictDigest = "sha256:request-payload-B";
  DeleteFileA(dbPath);
  snprintf(zJournal, sizeof(zJournal), "%s-journal", dbPath);
  DeleteFileA(zJournal);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T10.0 open database for transaction-identity reconciliation test");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db,
      "PRAGMA journal_mode=DELETE; PRAGMA synchronous=EXTRA;"
      "CREATE TABLE operation_log("
      " operation_id TEXT PRIMARY KEY,"
      " request_digest TEXT NOT NULL,"
      " outcome TEXT NOT NULL CHECK(outcome='APPLIED'));"
      "CREATE TABLE effect_log("
      " operation_id TEXT PRIMARY KEY REFERENCES operation_log(operation_id),"
      " effect_payload TEXT NOT NULL);");
  check(rc==SQLITE_OK && scalarInt(db, "PRAGMA synchronous", &syncMode)==SQLITE_OK && syncMode==3,
      "T10.1 create atomic operation/effect ledger with synchronous=EXTRA");
  resetProbe();
  rc = execSql(db,
      "BEGIN IMMEDIATE;"
      "INSERT INTO operation_log VALUES('op-ranace-20261224-0001','sha256:request-payload-A','APPLIED');"
      "INSERT INTO effect_log VALUES('op-ranace-20261224-0001','effect-payload-A');");
  check(rc==SQLITE_OK, "T10.2 stage operation identity and effect in one transaction");
  gArmFlushFailureAfterFlush = 1;
  rc = execSql(db, "COMMIT;");
  check(rc==SQLITE_IOERR_DIR_FSYNC,
      "T10.3 COMMIT returns SQLITE_IOERR_DIR_FSYNC after injected EXTRA post-delete directory flush failure");
  check(gNDirOpen==2 && gNDirFlush==2,
      "T10.4 fault is the second directory flush in the EXTRA commit path");
  resetProbe();
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T10.5 reopen database before deciding whether operation may be retried");
  if( rc!=SQLITE_OK ) goto cleanup;
  check(integrityOk(db), "T10.6 database integrity remains valid after ambiguous COMMIT result");
  count = -1;
  check(scalarInt(db,
      "SELECT count(*) FROM operation_log WHERE operation_id='op-ranace-20261224-0001' AND request_digest='sha256:request-payload-A' AND outcome='APPLIED'",
      &count)==SQLITE_OK && count==1,
      "T10.7 reconciliation finds the exact operation identity and matching request digest");
  count = -1;
  check(scalarInt(db,
      "SELECT count(*) FROM effect_log WHERE operation_id='op-ranace-20261224-0001' AND effect_payload='effect-payload-A'",
      &count)==SQLITE_OK && count==1,
      "T10.8 reconciliation confirms the corresponding effect record exists exactly once");
  /* Simulate a caller retry after the ambiguous result. The unique operation
  ** identity and effect key make the same request idempotent. */
  rc = execSql(db,
      "BEGIN IMMEDIATE;"
      "INSERT OR IGNORE INTO operation_log VALUES('op-ranace-20261224-0001','sha256:request-payload-A','APPLIED');"
      "INSERT OR IGNORE INTO effect_log VALUES('op-ranace-20261224-0001','effect-payload-A');"
      "COMMIT;");
  check(rc==SQLITE_OK, "T10.9 retry with same operation_id and request_digest is accepted as idempotent");
  count = -1;
  check(scalarInt(db,
      "SELECT count(*) FROM operation_log WHERE operation_id='op-ranace-20261224-0001'",
      &count)==SQLITE_OK && count==1,
      "T10.10 idempotent retry does not duplicate operation identity");
  count = -1;
  check(scalarInt(db,
      "SELECT count(*) FROM effect_log WHERE operation_id='op-ranace-20261224-0001'",
      &count)==SQLITE_OK && count==1,
      "T10.11 idempotent retry does not duplicate the effect");
  /* Same key with different content must not be treated as a retry. */
  count = -1;
  rc = scalarInt(db,
      "SELECT count(*) FROM operation_log WHERE operation_id='op-ranace-20261224-0001' AND request_digest='sha256:request-payload-B'",
      &count);
  check(rc==SQLITE_OK && count==0,
      "T10.12 same operation_id with a different request_digest is detected as a conflict, not a retry");
  check(execSql(db, "BEGIN IMMEDIATE; INSERT OR IGNORE INTO operation_log VALUES('op-ranace-20261224-0001','sha256:request-payload-B','APPLIED'); COMMIT;")==SQLITE_OK,
      "T10.13 conflicting-key probe remains non-destructive");
  count = -1;
  check(scalarInt(db,
      "SELECT count(*) FROM operation_log WHERE operation_id='op-ranace-20261224-0001' AND request_digest='sha256:request-payload-A'",
      &count)==SQLITE_OK && count==1,
      "T10.14 original request digest remains authoritative after conflicting retry");
  count = -1;
  check(scalarInt(db,
      "SELECT count(*) FROM effect_log WHERE operation_id='op-ranace-20261224-0001'",
      &count)==SQLITE_OK && count==1,
      "T10.15 conflicting retry produces no second effect");
  check(integrityOk(db), "T10.16 final operation/effect ledger integrity_check=ok");
cleanup:
  if( db ) sqlite3_close(db);
  DeleteFileA(dbPath);
  DeleteFileA(zJournal);
}

static void testWalMultiProcess(const char *exe, const char *dbPath){
  sqlite3 *db = 0;
  char sql[128], zWal[MAX_PATH], zShm[MAX_PATH];
  int rc, count = -1, childRc, nLog = -1, nCkpt = -1;
  DeleteFileA(dbPath);
  snprintf(zWal, sizeof(zWal), "%s-wal", dbPath);
  snprintf(zShm, sizeof(zShm), "%s-shm", dbPath);
  DeleteFileA(zWal); DeleteFileA(zShm);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T5.0 open database for multi-process WAL test");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db, "PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE t(x INTEGER); INSERT INTO t VALUES(1);");
  check(rc==SQLITE_OK && journalModeIs(db, "WAL"),
      "T5.1 WAL mode is active and baseline row is committed");
  sqlite3_busy_timeout(db, 5000);
  rc = execSql(db, "BEGIN");
  check(rc==SQLITE_OK && scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==1,
      "T5.2 parent establishes a read snapshot with one row");
  childRc = launchWalWriter(exe, dbPath);
  check(childRc==0, "T5.3 independent child process commits a WAL write while parent holds read snapshot");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==1,
      "T5.4 parent read snapshot remains stable while child commits");
  check(execSql(db, "COMMIT")==SQLITE_OK, "T5.5 parent read transaction completes");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T5.6 parent sees child commit after ending old read snapshot");
  rc = sqlite3_wal_checkpoint_v2(db, 0, SQLITE_CHECKPOINT_TRUNCATE, &nLog, &nCkpt);
  check(rc==SQLITE_OK, "T5.7 WAL TRUNCATE checkpoint completes after child closes");
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T5.8 reopen database after WAL checkpoint");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T5.9 multi-process WAL database integrity remains ok");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T5.10 both committed rows remain present after checkpoint and reopen");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath); DeleteFileA(zWal); DeleteFileA(zShm);
}


static void testWalMultiWriterContention(const char *exe, const char *dbPath){
  sqlite3 *db = 0;
  char zWal[MAX_PATH], zShm[MAX_PATH], eventName[160];
  HANDLE ready;
  PROCESS_INFORMATION pi;
  DWORD waitRc, childExit = 99;
  int rc, count = -1, started;
  DeleteFileA(dbPath);
  snprintf(zWal, sizeof(zWal), "%s-wal", dbPath);
  snprintf(zShm, sizeof(zShm), "%s-shm", dbPath);
  DeleteFileA(zWal); DeleteFileA(zShm);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T7.0 open database for multi-process WAL writer contention");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db, "PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE t(x INTEGER); INSERT INTO t VALUES(1);");
  check(rc==SQLITE_OK && journalModeIs(db, "WAL"),
      "T7.1 WAL mode active with baseline row");
  sqlite3_busy_timeout(db, 5000);
  rc = execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2);");
  check(rc==SQLITE_OK, "T7.2 parent acquires WAL writer lock and stages row");
  snprintf(eventName, sizeof(eventName), "Local\\RANACE_WAL_READY_%lu", GetCurrentProcessId());
  ready = CreateEventA(0, TRUE, FALSE, eventName);
  check(ready!=0, "T7.3 create child-ready synchronization event");
  if( !ready ){ sqlite3_close(db); return; }
  started = startWalWriterLock(exe, dbPath, eventName, 3, &pi);
  check(started==1, "T7.4 launch independent child writer process");
  if( !started ){ CloseHandle(ready); sqlite3_close(db); return; }
  waitRc = WaitForSingleObject(ready, 10000);
  check(waitRc==WAIT_OBJECT_0, "T7.5 child is ready and about to request writer lock");
  Sleep(500);
  rc = execSql(db, "COMMIT;");
  check(rc==SQLITE_OK, "T7.6 parent releases writer lock by committing");
  WaitForSingleObject(pi.hProcess, INFINITE);
  GetExitCodeProcess(pi.hProcess, &childExit);
  CloseHandle(pi.hThread);
  CloseHandle(pi.hProcess);
  CloseHandle(ready);
  check(childExit==0, "T7.7 child waits on busy handler, then commits after parent releases lock");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==3,
      "T7.8 parent sees both committed writer rows");
  rc = sqlite3_wal_checkpoint_v2(db, 0, SQLITE_CHECKPOINT_TRUNCATE, 0, 0);
  check(rc==SQLITE_OK, "T7.9 WAL checkpoint TRUNCATE succeeds after both writers finish");
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T7.10 reopen database after multi-writer WAL test");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T7.11 multi-writer WAL integrity_check remains ok");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==3,
      "T7.12 both writers' committed rows survive checkpoint and reopen");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath); DeleteFileA(zWal); DeleteFileA(zShm);
}


static void testWalManyWriters(const char *exe, const char *dbPath){
  enum { NWRITER = 8 };
  sqlite3 *db = 0;
  char zWal[MAX_PATH], zShm[MAX_PATH], eventName[NWRITER][160];
  HANDLE ready[NWRITER];
  PROCESS_INFORMATION pi[NWRITER];
  DWORD waitRc, exits[NWRITER];
  int i, rc, count = -1, started[NWRITER];
  DeleteFileA(dbPath);
  snprintf(zWal, sizeof(zWal), "%s-wal", dbPath);
  snprintf(zShm, sizeof(zShm), "%s-shm", dbPath);
  DeleteFileA(zWal); DeleteFileA(zShm);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T8.0 open WAL database for four-writer stress");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db, "PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE t(x INTEGER); INSERT INTO t VALUES(1);");
  check(rc==SQLITE_OK && journalModeIs(db, "WAL"), "T8.1 WAL mode active with baseline row");
  sqlite3_busy_timeout(db, 10000);
  rc = execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2);");
  check(rc==SQLITE_OK, "T8.2 parent holds WAL writer lock with staged row");
  for(i=0; i<NWRITER; i++){
    snprintf(eventName[i], sizeof(eventName[i]), "Local\\RANACE_WAL_STRESS_%lu_%d", GetCurrentProcessId(), i);
    ready[i] = CreateEventA(0, TRUE, FALSE, eventName[i]);
    started[i] = ready[i] ? startWalWriterLock(exe, dbPath, eventName[i], i+3, &pi[i]) : 0;
    check(ready[i]!=0 && started[i]==1, "T8.3 launch independent contending WAL writer");
  }
  for(i=0; i<NWRITER; i++){
    waitRc = ready[i] ? WaitForSingleObject(ready[i], 10000) : WAIT_FAILED;
    check(waitRc==WAIT_OBJECT_0, "T8.4 each child writer signals readiness before requesting lock");
  }
  Sleep(500);
  rc = execSql(db, "COMMIT;");
  check(rc==SQLITE_OK, "T8.5 parent releases WAL writer lock");
  for(i=0; i<NWRITER; i++){
    exits[i] = 99;
    if( started[i] ){
      WaitForSingleObject(pi[i].hProcess, INFINITE);
      GetExitCodeProcess(pi[i].hProcess, &exits[i]);
      CloseHandle(pi[i].hThread);
      CloseHandle(pi[i].hProcess);
    }
    if( ready[i] ) CloseHandle(ready[i]);
    check(exits[i]==0, "T8.6 contending child writer completes through busy handler");
  }
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==NWRITER+2,
      "T8.7 parent observes baseline, parent and all child writer rows");
  rc = sqlite3_wal_checkpoint_v2(db, 0, SQLITE_CHECKPOINT_TRUNCATE, 0, 0);
  check(rc==SQLITE_OK, "T8.8 WAL checkpoint TRUNCATE succeeds after writer stress");
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T8.9 reopen database after writer stress");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T8.10 stress database integrity_check remains ok");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==NWRITER+2,
      "T8.11 all writer rows survive checkpoint and reopen");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath); DeleteFileA(zWal); DeleteFileA(zShm);
}
static void testWalBusyTimeout(const char *exe, const char *dbPath){
  sqlite3 *db = 0;
  char zWal[MAX_PATH], zShm[MAX_PATH], eventName[160];
  HANDLE ready;
  PROCESS_INFORMATION pi;
  DWORD waitRc, childExit = 99;
  int rc, count = -1, started;
  DeleteFileA(dbPath);
  snprintf(zWal, sizeof(zWal), "%s-wal", dbPath);
  snprintf(zShm, sizeof(zShm), "%s-shm", dbPath);
  DeleteFileA(zWal); DeleteFileA(zShm);
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T9.0 open WAL database for busy-timeout test");
  if( rc!=SQLITE_OK ) return;
  rc = execSql(db, "PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE t(x INTEGER); INSERT INTO t VALUES(1);");
  check(rc==SQLITE_OK && journalModeIs(db, "WAL"), "T9.1 WAL mode active with baseline row");
  rc = execSql(db, "BEGIN IMMEDIATE; INSERT INTO t VALUES(2);");
  check(rc==SQLITE_OK, "T9.2 parent holds WAL writer lock");
  snprintf(eventName, sizeof(eventName), "Local\\RANACE_WAL_TIMEOUT_%lu", GetCurrentProcessId());
  ready = CreateEventA(0, TRUE, FALSE, eventName);
  check(ready!=0, "T9.3 create timeout child-ready event");
  if( !ready ){ sqlite3_close(db); return; }
  started = startWalWriterTimeout(exe, dbPath, eventName, &pi);
  check(started==1, "T9.4 launch child with 300ms busy timeout");
  if( !started ){ CloseHandle(ready); sqlite3_close(db); return; }
  waitRc = WaitForSingleObject(ready, 10000);
  check(waitRc==WAIT_OBJECT_0, "T9.5 timeout child ready before requesting lock");
  Sleep(600);
  WaitForSingleObject(pi.hProcess, INFINITE);
  GetExitCodeProcess(pi.hProcess, &childExit);
  CloseHandle(pi.hThread);
  CloseHandle(pi.hProcess);
  CloseHandle(ready);
  check(childExit==0, "T9.6 child busy handler times out with SQLITE_BUSY as configured");
  rc = execSql(db, "COMMIT;");
  check(rc==SQLITE_OK, "T9.7 parent can commit after child timeout");
  count = -1;
  check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T9.8 timed-out child did not commit a row");
  rc = sqlite3_wal_checkpoint_v2(db, 0, SQLITE_CHECKPOINT_TRUNCATE, 0, 0);
  check(rc==SQLITE_OK, "T9.9 WAL checkpoint completes after timeout case");
  sqlite3_close(db);
  db = 0;
  rc = openDb(dbPath, &db);
  check(rc==SQLITE_OK, "T9.10 reopen database after busy timeout");
  if( rc==SQLITE_OK ){
    check(integrityOk(db), "T9.11 timeout-case integrity_check remains ok");
    check(scalarInt(db, "SELECT count(*) FROM t", &count)==SQLITE_OK && count==2,
      "T9.12 committed rows remain correct after timeout and reopen");
    sqlite3_close(db);
  }
  DeleteFileA(dbPath); DeleteFileA(zWal); DeleteFileA(zShm);
}
int main(int argc, char **argv){
  char temp[MAX_PATH], dbPath[MAX_PATH], dbPathFlush[MAX_PATH], dbPathMode[MAX_PATH];
  DWORD n;
  if( argc==3 && (strcmp(argv[1], "--crash-before-sync")==0 || strcmp(argv[1], "--crash-before-flush")==0) ){
    return childCrashBeforeJournalSync(argv[2], strcmp(argv[1], "--crash-before-flush")==0);
  }
  if( argc==7 && strcmp(argv[1], "--receipt-atomic")==0 ){
    return childAtomicReceipt(argv[2],argv[3],argv[4],argv[5],atoi(argv[6]));
  }
  if( argc==8 && strcmp(argv[1], "--effect-delivery")==0 ){
    return childEffectDelivery(argv[2],atoi(argv[3]),argv[4],argv[5],argv[6],atoi(argv[7]));
  }
  if( argc==6 && strcmp(argv[1], "--external-fence-effect")==0 ){
    return childExternalFenceEffect(argv[2],atoi(argv[3]),argv[4],argv[5]);
  }
  if( argc==4 && strcmp(argv[1], "--dispatcher-crash-claim")==0 ){
    return childDispatcherCrashClaim(argv[2],atoi(argv[3]));
  }
  if( argc==6 && strcmp(argv[1], "--dispatcher-claim")==0 ){
    return childDispatcherClaim(argv[2],argv[3],argv[4],argv[5]);
  }
  if( argc==5 && strcmp(argv[1], "--dispatcher-effect")==0 ){
    return childDispatcherEffect(argv[2],argv[3],atoi(argv[4]));
  }
  if( argc==3 && strcmp(argv[1], "--wal-writer")==0 ){
    return childWalWriter(argv[2]);
  }
  if( argc==5 && strcmp(argv[1], "--wal-writer-lock")==0 ){
    return childWalWriterLock(argv[2], argv[3], atoi(argv[4]));
  }
  if( argc==4 && strcmp(argv[1], "--wal-writer-timeout")==0 ){
    return childWalWriterTimeout(argv[2], argv[3]);
  }
  if( !setupVfs() ){
    printf("FAIL initialize win32 VFS syscall hooks\n");
    return 2;
  }
  n = GetCurrentDirectoryA(sizeof(temp), temp);
  if( n==0 || n>=sizeof(temp) ){
    printf("FAIL GetCurrentDirectoryA\n");
    return 2;
  }
  snprintf(dbPath, sizeof(dbPath), "%s\\ranace-txn-%lu.db", temp, GetCurrentProcessId());
  testCrashRecovery(argv[0], dbPath, 0);
  snprintf(dbPathFlush, sizeof(dbPathFlush), "%s-flush", dbPath);
  testCrashRecovery(argv[0], dbPathFlush, 1);
  testPagerCommitUsesCreationSync(dbPath, 1);
  testPagerCommitUsesCreationSync(dbPath, 0);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-persist", dbPath);
  testJournalModeReuse(dbPathMode, "PERSIST");
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-truncate", dbPath);
  testJournalModeReuse(dbPathMode, "TRUNCATE");
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-wal", dbPath);
  testJournalModeReuse(dbPathMode, "WAL");
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-sync-full", dbPath);
  testSynchronousMode(dbPathMode, "FULL", 2, 1);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-sync-normal", dbPath);
  testSynchronousMode(dbPathMode, "NORMAL", 1, 1);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-sync-extra", dbPath);
  testSynchronousMode(dbPathMode, "EXTRA", 3, 2);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-sync-off", dbPath);
  testSynchronousMode(dbPathMode, "OFF", 0, 0);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-extra-open-fail", dbPath);
  testExtraDeleteSyncFailure(dbPathMode, 0);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-extra-flush-fail", dbPath);
  testExtraDeleteSyncFailure(dbPathMode, 1);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-idempotent-reconcile", dbPath);
  testIdempotentReconciliation(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-reconcile-negative", dbPath);
  testReconciliationNegativeStates(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-outbox-inbox", dbPath);
  testOutboxInboxIdempotency(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-receiver-ack-ambiguous", dbPath);
  testReceiverAckAmbiguousCommit(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-dispatcher-claim", dbPath);
  testDispatcherClaimFencing(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-dispatcher-multiprocess", dbPath);
  testDispatcherMultiProcessRace(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-dispatcher-crash-windows", dbPath);
  testDispatcherCrashWindows(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-external-effect-fence", dbPath);
  testExternalEffectSinkFencing(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-effect-receipt-recovery", dbPath);
  testEffectCommitReceiptRecovery(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-receipt-origin-replay", dbPath);
  testReceiptOriginBindingAndReplay(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-receipt-key-rotation-csprng", dbPath);
  testReceiptKeyRotationAndCsprng(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-receipt-ledger-full", dbPath);
  testReceiptLedgerFullFailClosed(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-receipt-ledger-busy-readonly", dbPath);
  testReceiptLedgerBusyAndReadonly(dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-receipt-crash-atomic-rollback", dbPath);
  testReceiptCrashAtomicRollback(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-atomic-receipt-consumption", dbPath);
  testAtomicReceiptConsumption(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-wal-multiprocess", dbPath);
  testWalMultiProcess(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-wal-multiwriter", dbPath);
  testWalMultiWriterContention(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-wal-many-writers-r1", dbPath);
  testWalManyWriters(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-wal-many-writers-r2", dbPath);
  testWalManyWriters(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-wal-many-writers-r3", dbPath);
  testWalManyWriters(argv[0], dbPathMode);
  snprintf(dbPathMode, sizeof(dbPathMode), "%s-wal-busy-timeout", dbPath);
  testWalBusyTimeout(argv[0], dbPathMode);
  printf("%s: %d transaction check(s) failed\n",
      gFailures ? "FAILED" : "PASSED", gFailures);
  fflush(stdout);
  return gFailures ? 1 : 0;
}