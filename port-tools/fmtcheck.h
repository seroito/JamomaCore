/*
 * fmtcheck.h: only for the format-string check build (cmake -DJAMOMA057_FORMAT_CHECK=ON, Linux gcc), never in
 * real builds. Adapted from LitterPower's tools/fmtcheck.h (2026-11-26: such checks found "%s" without an
 * argument, a crash risk, and 56 size mismatches there).
 *
 * gcc compares format and argument *types*. On Linux t_atom_long and t_ptr_int are intptr_t = long, so a "%ld"
 * for a t_atom_long passes, but on Windows x64 they are long long and `long` has 32 bits. intptr_t/uintptr_t are
 * therefore made long long here, as on Windows, before the Max SDK headers define those types from them.
 * Then Max's post()/error()/object_post()/object_error()/object_warn() and Jamoma's TTLog*() are declared
 * printf-like, so every format string is checked against its arguments (-Werror=format).
 */
#include <stdint.h>
#ifdef __cplusplus
#include <cstdint>	// before the macros: its include guard keeps later includes from re-reading it
#endif
#define intptr_t long long
#define uintptr_t unsigned long long

#ifdef __cplusplus
extern "C++" {
#endif
void TTLogMessage(const char* message, ...) __attribute__((format(printf, 1, 2)));
void TTLogWarning(const char* message, ...) __attribute__((format(printf, 1, 2)));
void TTLogError(const char* message, ...) __attribute__((format(printf, 1, 2)));
void TTLogDebug(const char* message, ...) __attribute__((format(printf, 1, 2)));
#ifdef __cplusplus
}
#endif

#if __has_include("ext.h")
#include "ext.h"
#include "ext_obex.h"
#ifdef __cplusplus
extern "C" {
#endif
void object_post(t_object* x, C74_CONST char* s, ...) __attribute__((format(printf, 2, 3)));
void object_error(t_object* x, C74_CONST char* s, ...) __attribute__((format(printf, 2, 3)));
void object_warn(t_object* x, C74_CONST char* s, ...) __attribute__((format(printf, 2, 3)));
void jamoma057_fmtcheck_post(const char* s, ...) __attribute__((format(printf, 1, 2)));
#ifdef __cplusplus
}
#endif
#undef post
#undef error
#define post(...) jamoma057_fmtcheck_post(__VA_ARGS__)
#define error(...) jamoma057_fmtcheck_post(__VA_ARGS__)
#endif
