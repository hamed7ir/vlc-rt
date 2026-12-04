/* kitrun: run one command for the FFmpeg PGO training kit (vlc-rt).
 *
 *   kitrun.exe <seconds> <program> [arguments...]
 *
 * - Sets the error mode first, so a crashing ffmpeg.exe gets no "has stopped working" window: the
 *   child inherits SEM_NOGPFAULTERRORBOX and the run goes on unattended.
 * - Runs the program in a job object and ends the whole job after <seconds> of wall time (a stuck
 *   decoder can't stop the kit).
 * - Passes the rest of its own command line to the program exactly as it was written (quotes too).
 * - Keeps the system and the screen awake while the program runs (SetThreadExecutionState).
 * - Prints one line "kitrun: exit=<code> ms=<wall ms> cpu=<cpu ms>" (or "timeout") to stdout, and returns the program's
 *   exit code, 0x7FFF0001 when the time ran out, 0x7FFF0002 when the program couldn't start.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <wchar.h>

/* skip one command-line token the way the CRT splits argv (quotes group, backslashes before a quote) */
static const wchar_t *skip_token(const wchar_t *p)
{
    int quoted = 0;
    while (*p == L' ' || *p == L'\t')
        p++;
    while (*p && (quoted || (*p != L' ' && *p != L'\t'))) {
        if (*p == L'\\') {
            const wchar_t *q = p;
            while (*q == L'\\')
                q++;
            if (*q == L'"') {
                size_t n = (size_t)(q - p);
                p = q;
                if (n % 2) { p++; continue; } /* escaped quote */
            } else {
                p = q;
                continue;
            }
        }
        if (*p == L'"')
            quoted = !quoted;
        p++;
    }
    while (*p == L' ' || *p == L'\t')
        p++;
    return p;
}

int wmain(int argc, wchar_t **argv)
{
    if (argc < 3) {
        fwprintf(stderr, L"usage: kitrun <seconds> <program> [arguments...]\n");
        return 0x7FFF0002;
    }
    SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX);
    /* keep the tablet and its screen awake while a command runs: the kit runs for an hour or more, and on
       connected-standby tablets a sleeping screen also stops desktop programs */
    SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED);

    DWORD seconds = (DWORD)_wtoi(argv[1]);
    if (seconds == 0)
        seconds = 600;
    const wchar_t *cmd = skip_token(skip_token(GetCommandLineW())); /* drop "kitrun" and <seconds> */
    size_t len = wcslen(cmd);
    wchar_t *line = (wchar_t *)HeapAlloc(GetProcessHeap(), 0, (len + 1) * sizeof(wchar_t));
    if (!line)
        return 0x7FFF0002;
    memcpy(line, cmd, (len + 1) * sizeof(wchar_t));

    HANDLE job = CreateJobObjectW(NULL, NULL);
    if (job) {
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION li;
        ZeroMemory(&li, sizeof li);
        /* the job dies with kitrun: closing the kit's window ends a running ffmpeg too */
        li.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION;
        SetInformationJobObject(job, JobObjectExtendedLimitInformation, &li, sizeof li);
    }

    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof si);
    si.cb = sizeof si;
    ZeroMemory(&pi, sizeof pi);
    ULONGLONG t0 = GetTickCount64();
    if (!CreateProcessW(NULL, line, NULL, NULL, TRUE, CREATE_SUSPENDED, NULL, NULL, &si, &pi)) {
        wprintf(L"kitrun: cannot start (error %lu): %ls\n", GetLastError(), line);
        fflush(stdout);
        return 0x7FFF0002;
    }
    if (job)
        AssignProcessToJobObject(job, pi.hProcess);
    ResumeThread(pi.hThread);
    CloseHandle(pi.hThread);

    DWORD code = 0;
    DWORD w = WaitForSingleObject(pi.hProcess, seconds * 1000);
    ULONGLONG ms = GetTickCount64() - t0;
    /* cpu= : user + kernel time of the program itself, ms (12-03: for playback a/b runs, where wall time is
       fixed by the clip; appended at the end so older parsers of "exit=.. ms=.." still match) */
    FILETIME ft_create, ft_exit, ft_kernel, ft_user;
    ULONGLONG cpu = 0;
    if (w == WAIT_TIMEOUT) {
        if (job)
            TerminateJobObject(job, 0x7FFF0001);
        TerminateProcess(pi.hProcess, 0x7FFF0001);
        WaitForSingleObject(pi.hProcess, 10000);
        if (GetProcessTimes(pi.hProcess, &ft_create, &ft_exit, &ft_kernel, &ft_user))
            cpu = ((((ULONGLONG)ft_kernel.dwHighDateTime << 32) | ft_kernel.dwLowDateTime) +
                   (((ULONGLONG)ft_user.dwHighDateTime << 32) | ft_user.dwLowDateTime)) / 10000;
        wprintf(L"kitrun: timeout after %lu s ms=%llu cpu=%llu\n", seconds, ms, cpu);
        code = 0x7FFF0001;
    } else {
        GetExitCodeProcess(pi.hProcess, &code);
        if (GetProcessTimes(pi.hProcess, &ft_create, &ft_exit, &ft_kernel, &ft_user))
            cpu = ((((ULONGLONG)ft_kernel.dwHighDateTime << 32) | ft_kernel.dwLowDateTime) +
                   (((ULONGLONG)ft_user.dwHighDateTime << 32) | ft_user.dwLowDateTime)) / 10000;
        wprintf(L"kitrun: exit=%ld ms=%llu cpu=%llu\n", (long)code, ms, cpu);
    }
    fflush(stdout);
    CloseHandle(pi.hProcess);
    if (job)
        CloseHandle(job);
    return (int)code;
}
