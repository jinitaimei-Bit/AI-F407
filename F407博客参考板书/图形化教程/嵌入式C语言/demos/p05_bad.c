/* 两段故意的错误，收集 gcc 的原话 */
int main(void)
{
    int a = 1, b = 2;
    const int *pc = &a;
    int *const  cp = &a;
    *pc = 5;                 /* error: assignment of read-only location */
    cp = &b;                 /* error: assignment of read-only variable */
    (void)a; (void)b;
    return 0;
}
