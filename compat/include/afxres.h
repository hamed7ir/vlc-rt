/* vlc-rt: <afxres.h> without MFC (mingw-w64 ships this small one; the MSVC tree here has ATL but not MFC).
 * .rc files include it for the resource definitions and IDC_STATIC (12-02: libgpg-error's versioninfo.rc).
 */
#ifndef VLCRT_AFXRES_H
#define VLCRT_AFXRES_H

#ifdef RC_INVOKED
#include <winresrc.h>
#else
#include <windows.h>
#endif

#ifndef IDC_STATIC
#define IDC_STATIC (-1)
#endif

#endif /* VLCRT_AFXRES_H */
