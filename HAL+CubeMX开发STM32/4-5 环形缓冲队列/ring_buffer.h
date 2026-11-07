#ifndef __RING_BUFFER_H__
#define __RING_BUFFER_H__

#include <stdint.h>
#include <stddef.h>

/*
 * 环形缓冲区大小。
 *
 * 必须是 2 的幂（8/16/32/.../256/512），因为下面用“按位与”代替“取模”，
 * 速度快，而且不会出现负数下标。
 *
 * 注意：实际最多只能存 RING_BUFFER_SIZE - 1 个字节。
 * 空出一个位置，用来区分“满”和“空”。
 */
#define RING_BUFFER_SIZE        256U
#define RING_BUFFER_MASK        (RING_BUFFER_SIZE - 1U)

#if ((RING_BUFFER_SIZE & RING_BUFFER_MASK) != 0U)
#error "RING_BUFFER_SIZE must be a power of two"
#endif

/*
 * 单生产者 / 单消费者环形队列：
 *   - 生产者（串口中断 / DMA 回调）只写 head；
 *   - 消费者（main / 任务）只写 tail；
 *   - 两边都不需要关中断，只要遵守“一个人写 head，一个人写 tail”。
 *
 * 如果出现多个生产者或多个消费者，就必须加临界区/互斥锁，
 * 这个简化版不再适用。
 */
typedef struct
{
    uint8_t           data[RING_BUFFER_SIZE];
    volatile uint16_t head;     /* 写指针：生产者改 */
    volatile uint16_t tail;     /* 读指针：消费者改 */
} RingBuffer_t;

/* 初始化：清空队列 */
void RingBuffer_Init(RingBuffer_t *rb);

/* 当前有多少个字节可读 */
uint16_t RingBuffer_Count(const RingBuffer_t *rb);

/* 当前还能再写多少个字节 */
uint16_t RingBuffer_Free(const RingBuffer_t *rb);

/* 清空队列（只在确定没有并发读写时调用） */
void RingBuffer_Clear(RingBuffer_t *rb);

/*
 * 写入一个字节：
 *   返回 1 = 成功；
 *   返回 0 = 队列满，调用者要决定“丢新数据”还是“覆盖旧数据”。
 *
 * 这个函数给生产者（ISR/DMA 回调）调用。
 */
uint8_t RingBuffer_PutByte(RingBuffer_t *rb, uint8_t byte);

/*
 * 读出一个字节：
 *   返回 1 = 成功；
 *   返回 0 = 队列空。
 *
 * 这个函数给消费者（main）调用。
 */
uint8_t RingBuffer_GetByte(RingBuffer_t *rb, uint8_t *byte);

/* 批量写入：返回实际写入的字节数（可能小于 len，表示队列满了） */
uint16_t RingBuffer_Put(RingBuffer_t *rb, const uint8_t *data, uint16_t len);

/* 批量读出：返回实际读出的字节数（可能小于 len，表示队列空了） */
uint16_t RingBuffer_Get(RingBuffer_t *rb, uint8_t *data, uint16_t len);

#endif /* __RING_BUFFER_H__ */
