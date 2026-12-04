/* vlc-rt: <dirent.h> for the MSVC C runtime (UCRT has none), the same API and behaviour as mingw-w64's:
 *   DIR / struct dirent / opendir readdir closedir rewinddir  (narrow names, current code page)
 *   _WDIR / struct _wdirent / _wopendir _wreaddir _wclosedir _wrewinddir  (UTF-16, what VLC's win32 code uses)
 * Built on the UCRT's _wfindfirst64 / _wfindnext64, so no <windows.h> comes in with it. Header-only.
 */
#ifndef VLCRT_DIRENT_H
#define VLCRT_DIRENT_H

#include <io.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>
#include <errno.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#ifndef NAME_MAX
#define NAME_MAX 260
#endif

struct _wdirent {
    long d_ino;
    unsigned short d_reclen;
    unsigned short d_namlen;
    wchar_t d_name[260];
};

typedef struct {
    struct _wfinddata64_t dd_dta;   /* data of the last find */
    struct _wdirent dd_dir;         /* the entry readdir returns */
    intptr_t dd_handle;             /* _wfindfirst64 handle, -1 before the first read */
    int dd_stat;                    /* 0 = not read yet, >0 = entries read, -1 = at the end */
    wchar_t dd_name[1];             /* the search pattern ("dir\*"), allocated with the struct */
} _WDIR;

static __inline _WDIR *_wopendir(const wchar_t *path)
{
    size_t n;
    _WDIR *d;
    struct _stat64 st;
    if (path == NULL) { errno = EFAULT; return NULL; }
    if (path[0] == L'\0') { errno = ENOENT; return NULL; }
    if (_wstat64(path, &st) != 0) return NULL;          /* errno from _wstat64 */
    if (!(st.st_mode & _S_IFDIR)) { errno = ENOTDIR; return NULL; }
    n = wcslen(path);
    d = (_WDIR *)malloc(sizeof(_WDIR) + (n + 3) * sizeof(wchar_t));
    if (d == NULL) { errno = ENOMEM; return NULL; }
    memcpy(d->dd_name, path, n * sizeof(wchar_t));
    if (n > 0 && d->dd_name[n - 1] != L'\\' && d->dd_name[n - 1] != L'/' && d->dd_name[n - 1] != L':')
        d->dd_name[n++] = L'\\';
    d->dd_name[n++] = L'*';
    d->dd_name[n] = L'\0';
    d->dd_handle = -1;
    d->dd_stat = 0;
    d->dd_dir.d_ino = 0;
    d->dd_dir.d_reclen = 0;
    d->dd_dir.d_namlen = 0;
    d->dd_dir.d_name[0] = L'\0';
    return d;
}

static __inline struct _wdirent *_wreaddir(_WDIR *d)
{
    size_t n;
    if (d == NULL) { errno = EFAULT; return NULL; }
    if (d->dd_stat < 0) return NULL;                        /* at the end */
    if (d->dd_stat == 0) {
        d->dd_handle = _wfindfirst64(d->dd_name, &d->dd_dta);
        if (d->dd_handle == -1) { d->dd_stat = -1; return NULL; }
    } else if (_wfindnext64(d->dd_handle, &d->dd_dta) != 0) {
        _findclose(d->dd_handle);
        d->dd_handle = -1;
        d->dd_stat = -1;
        return NULL;
    }
    d->dd_stat++;
    n = wcslen(d->dd_dta.name);
    if (n >= sizeof(d->dd_dir.d_name) / sizeof(wchar_t))
        n = sizeof(d->dd_dir.d_name) / sizeof(wchar_t) - 1;
    memcpy(d->dd_dir.d_name, d->dd_dta.name, n * sizeof(wchar_t));
    d->dd_dir.d_name[n] = L'\0';
    d->dd_dir.d_namlen = (unsigned short)n;
    d->dd_dir.d_reclen = (unsigned short)sizeof(struct _wdirent);
    return &d->dd_dir;
}

static __inline int _wclosedir(_WDIR *d)
{
    if (d == NULL) { errno = EFAULT; return -1; }
    if (d->dd_handle != -1) _findclose(d->dd_handle);
    free(d);
    return 0;
}

static __inline void _wrewinddir(_WDIR *d)
{
    if (d == NULL) return;
    if (d->dd_handle != -1) _findclose(d->dd_handle);
    d->dd_handle = -1;
    d->dd_stat = 0;
}

/* narrow variant (current code page, as mingw-w64's) */
struct dirent {
    long d_ino;
    unsigned short d_reclen;
    unsigned short d_namlen;
    char d_name[260 * 3];
};

typedef struct {
    _WDIR *wdir;
    struct dirent ent;
} DIR;

static __inline DIR *opendir(const char *path)
{
    size_t n;
    wchar_t *w;
    DIR *d;
    if (path == NULL) { errno = EFAULT; return NULL; }
    n = mbstowcs(NULL, path, 0);
    if (n == (size_t)-1) { errno = EINVAL; return NULL; }
    w = (wchar_t *)malloc((n + 1) * sizeof(wchar_t));
    if (w == NULL) { errno = ENOMEM; return NULL; }
    mbstowcs(w, path, n + 1);
    d = (DIR *)malloc(sizeof(DIR));
    if (d == NULL) { free(w); errno = ENOMEM; return NULL; }
    d->wdir = _wopendir(w);
    free(w);
    if (d->wdir == NULL) { free(d); return NULL; }
    return d;
}

static __inline struct dirent *readdir(DIR *d)
{
    struct _wdirent *we;
    size_t n;
    if (d == NULL) { errno = EFAULT; return NULL; }
    we = _wreaddir(d->wdir);
    if (we == NULL) return NULL;
    n = wcstombs(d->ent.d_name, we->d_name, sizeof(d->ent.d_name) - 1);
    if (n == (size_t)-1) n = 0;
    d->ent.d_name[n] = '\0';
    d->ent.d_namlen = (unsigned short)n;
    d->ent.d_reclen = (unsigned short)sizeof(struct dirent);
    d->ent.d_ino = 0;
    return &d->ent;
}

static __inline int closedir(DIR *d)
{
    int r;
    if (d == NULL) { errno = EFAULT; return -1; }
    r = _wclosedir(d->wdir);
    free(d);
    return r;
}

static __inline void rewinddir(DIR *d)
{
    if (d != NULL) _wrewinddir(d->wdir);
}

/* the TCHAR-generic names mingw-w64's dirent.h has (gnutls's x509/verify-high2.c uses them, 12-02) */
#if defined(_UNICODE) || defined(UNICODE)
# define _TDIR       _WDIR
# define _tdirent    _wdirent
# define _topendir   _wopendir
# define _treaddir   _wreaddir
# define _tclosedir  _wclosedir
# define _trewinddir _wrewinddir
#else
# define _TDIR       DIR
# define _tdirent    dirent
# define _topendir   opendir
# define _treaddir   readdir
# define _tclosedir  closedir
# define _trewinddir rewinddir
#endif

#ifdef __cplusplus
}
#endif

#endif /* VLCRT_DIRENT_H */
