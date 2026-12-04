/* vlc-rt: <string.h> = the UCRT's plus strcasecmp/strncasecmp, as mingw-w64's string.h has them (VLC calls
 * strncasecmp after including only <string.h>). inline functions over _stricmp/_strnicmp, not macros: code that
 * declares them again (int strcasecmp(...);) still builds. VLC's configure gets ac_cv_func_strcasecmp=yes, so its
 * compat/strcasecmp.c (a second definition) stays out.
 */
#include_next <string.h>

#ifndef VLCRT_STRING_H
#define VLCRT_STRING_H

#ifdef __cplusplus
extern "C" {
#endif

static __inline int strcasecmp(const char *a, const char *b) { return _stricmp(a, b); }
static __inline int strncasecmp(const char *a, const char *b, size_t n) { return _strnicmp(a, b, n); }

#ifdef __cplusplus
}
#endif

#endif /* VLCRT_STRING_H */
