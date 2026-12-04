/* vlc-rt: the SDK's <iphlpapi.h> needs the Windows types first; mingw-w64's pulls them in itself.
 * VLC's configure test for if_nametoindex() includes it alone. winsock2.h before windows.h, as always.
 */
#ifndef VLCRT_IPHLPAPI_H
#define VLCRT_IPHLPAPI_H
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include_next <iphlpapi.h>
#endif
