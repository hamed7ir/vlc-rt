/* vlc-rt: the SDK's <ksmedia.h> wants <ks.h> first (#error otherwise); mingw-w64's includes it itself. */
#ifndef VLCRT_KSMEDIA_H
#define VLCRT_KSMEDIA_H
#include <windows.h>
#include <ks.h>
#include_next <ksmedia.h>
#endif
