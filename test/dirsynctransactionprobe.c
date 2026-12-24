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

int main(int argc, char **argv){
  char temp[MAX_PATH], dbPath[MAX_PATH], dbPathFlush[MAX_PATH], dbPathMode[MAX_PATH];
  DWORD n;
  if( argc==3 && (strcmp(argv[1], "--crash-before-sync")==0 || strcmp(argv[1], "--crash-before-flush")==0) ){
    return childCrashBeforeJournalSync(argv[2], strcmp(argv[1], "--crash-before-flush")==0);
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
  printf("%s: %d transaction check(s) failed\n",
      gFailures ? "FAILED" : "PASSED", gFailures);
  fflush(stdout);
  return gFailures ? 1 : 0;
}