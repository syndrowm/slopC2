/* No-CRT Windows harness: maps an embedded PIC blob, calls pic_entry, prints output. */
typedef unsigned long long u64;
typedef unsigned int u32;
typedef unsigned char u8;
typedef unsigned long long size_t;
typedef void *handle;

__declspec(dllimport) void *__stdcall VirtualAlloc(void *addr, u64 size, u32 type, u32 protect);
__declspec(dllimport) int __stdcall VirtualProtect(void *addr, u64 size, u32 newprot, u32 *old);
__declspec(dllimport) handle __stdcall GetStdHandle(u32 n);
__declspec(dllimport) int __stdcall WriteFile(handle h, const void *buf, u32 n, u32 *written, void *ov);
__declspec(dllimport) void __stdcall ExitProcess(u32 code);

#include "pic_blob.inc"

typedef int (__cdecl *pic_fn)(u8 *, size_t);
static u8 out[128];

int __cdecl main(void) {
    void *mem = VirtualAlloc(0, 4096, 0x3000, 0x04);
    if (!mem) ExitProcess(2);
    u8 *p = (u8 *)mem;
    for (u32 i = 0; i < pic_blob_len; i++) p[i] = pic_blob[i];
    u32 old = 0;
    if (!VirtualProtect(mem, 4096, 0x20, &old)) ExitProcess(3);
    for (u32 i = 0; i < sizeof(out); i++) out[i] = 0;
    pic_fn fn = (pic_fn)(p + PIC_ENTRY_OFFSET);
    int r = fn(out, 64);
    if (r < 0) ExitProcess(4);
    u32 written = 0;
    if (!WriteFile(GetStdHandle((u32)-11), out, (u32)r, &written, 0)) ExitProcess(5);
    ExitProcess(r == 21 ? 0 : 6);
}
