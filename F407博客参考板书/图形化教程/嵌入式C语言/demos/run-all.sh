#!/bin/sh
# 把本文所有示例重新编译并跑一遍。
# 用法：在 demos/ 目录下执行 `sh run-all.sh`（Windows 下用 Git Bash）。
# 期望：每个程序都真的编译通过；带 _bad 后缀的故意编译失败，用来对照报错原文。

FLAGS="-std=c11 -Wall -Wextra -O0"
PASS=0; FAIL=0

# 这两个没有 main()：_vol.c 用来看汇编，p09_bounds.c 用来看 warning，只需编译。
COMPILE_ONLY="_vol.c p09_bounds.c p09_oob_warn.c"

for f in *.c; do
  base="${f%.c}"
  case " $COMPILE_ONLY " in *" $f "*)
    echo "################ $f   （只看编译结果，不运行）"
    case "$f" in
      _vol.c) gcc -std=c11 -O2 -S "$f" -o - 2>&1 | grep -A9 '^wait_' ;;
      *)      gcc -std=c11 -Wall -Wextra -O2 -c "$f" -o /dev/null 2>&1 ;;
    esac
    PASS=$((PASS+1)); echo; continue ;;
  esac
  case "$base" in *_bad) expect=fail ;; *) expect=ok ;; esac
  echo "################ $f"
  if gcc $FLAGS "$f" -o ".out_$base" 2>&1; then
    [ "$expect" = fail ] && echo "!! 预期编译失败，实际却通过了" && FAIL=$((FAIL+1))
    ./.out_$base; echo "-- exit $? --"
    [ "$expect" = ok ] && PASS=$((PASS+1))
  else
    [ "$expect" = fail ] && echo "== 如期失败（这就是这一节要看的东西）" && PASS=$((PASS+1)) \
                         || FAIL=$((FAIL+1))
  fi
  rm -f ".out_$base"
  echo
done

for d in t05_extern t05_extern_bad t04_guard_ok t04_guard_bad; do
  [ -d "$d" ] || continue
  echo "################ 多文件工程 $d/"
  (cd "$d" && gcc $FLAGS *.c -o "../.out_$d" 2>&1 && "../.out_$d"; echo "-- exit $? --")
  rm -f ".out_$d"
  echo
done

echo "=============================="
echo "符合预期 $PASS 个，不符合预期 $FAIL 个"
[ "$FAIL" = 0 ]
