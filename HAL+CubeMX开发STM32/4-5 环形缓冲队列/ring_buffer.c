#include "ring_buffer.h"

/*
 * 头尾指针的含义：
 *
 *   head = 下一个要写入的位置
 *   tail = 下一个要读出的位置
 *
 * 空：head == tail
 * 满：head + 1 == tail（留一个空位）
 *
 * 例如容量 8：
 *
 *   tail          head
 *    v             v
 *   [ ][ ][ ][ ][ ][ ][ ][ ]
 *
 * 写入时先写 data[head]，再让 head 前进；
 * 读出时先取 data[tail]，再让 tail 前进。
 */

void RingBuffer_Init(RingBuffer_t *rb)
{
    if (rb == NULL)
    {
        return;
    }

    rb->head = 0U;
    rb->tail = 0U;
}

uint16_t RingBuffer_Count(const RingBuffer_t *rb)
{
    if (rb == NULL)
    {
        return 0U;
    }

    /*
     * 无符号减法会自动“绕回”，再与 mask 就是环形距离。
     * 例如 head=1、tail=7、size=8：
     *   1 - 7 = 0xFFFE（16 位无符号回绕）
     *   0xFFFE & 7 = 6，确实是 6 个字节。
     */
    return (uint16_t)((rb->head - rb->tail) & RING_BUFFER_MASK);
}

uint16_t RingBuffer_Free(const RingBuffer_t *rb)
{
    if (rb == NULL)
    {
        return 0U;
    }

    /* 最多存 SIZE - 1 个字节 */
    return (uint16_t)((RING_BUFFER_SIZE - 1U) - RingBuffer_Count(rb));
}

void RingBuffer_Clear(RingBuffer_t *rb)
{
    if (rb == NULL)
    {
        return;
    }

    rb->tail = rb->head;
}

uint8_t RingBuffer_PutByte(RingBuffer_t *rb, uint8_t byte)
{
    uint16_t next;

    if (rb == NULL)
    {
        return 0U;
    }

    next = (uint16_t)((rb->head + 1U) & RING_BUFFER_MASK);

    if (next == rb->tail)
    {
        return 0U;              /* 满：留一个空位，不能覆盖未读数据 */
    }

    rb->data[rb->head] = byte;
    rb->head = next;            /* 先写数据，再移动 head */

    return 1U;
}

uint8_t RingBuffer_GetByte(RingBuffer_t *rb, uint8_t *byte)
{
    if ((rb == NULL) || (byte == NULL))
    {
        return 0U;
    }

    if (rb->head == rb->tail)
    {
        return 0U;              /* 空 */
    }

    *byte = rb->data[rb->tail];
    rb->tail = (uint16_t)((rb->tail + 1U) & RING_BUFFER_MASK);

    return 1U;
}

uint16_t RingBuffer_Put(RingBuffer_t *rb, const uint8_t *data, uint16_t len)
{
    uint16_t written = 0U;

    if ((rb == NULL) || (data == NULL))
    {
        return 0U;
    }

    while ((written < len) && (RingBuffer_PutByte(rb, data[written]) != 0U))
    {
        written++;
    }

    return written;
}

uint16_t RingBuffer_Get(RingBuffer_t *rb, uint8_t *data, uint16_t len)
{
    uint16_t read = 0U;

    if ((rb == NULL) || (data == NULL))
    {
        return 0U;
    }

    while ((read < len) && (RingBuffer_GetByte(rb, &data[read]) != 0U))
    {
        read++;
    }

    return read;
}
