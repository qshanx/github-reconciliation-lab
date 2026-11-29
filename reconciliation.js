const orders = [
  { id: 'PO-101', item: '收纳盒', cents: 12000 },
  { id: 'PO-102', item: '封箱胶带', cents: 8600 },
  { id: 'PO-103', item: '纸箱', cents: 24000 },
  { id: 'PO-104', item: '标签纸', cents: 5400 },
];

const batches = {
  A: [
    { ref: 'PAY-A01', orderId: 'PO-101', cents: 12000 },
    { ref: 'PAY-A02', orderId: 'PO-102', cents: 8600 },
    { ref: 'PAY-A03', orderId: 'PO-103', cents: 22000 },
  ],
  B: orders.map((order, index) => ({
    ref: `PAY-B0${index + 1}`,
    orderId: order.id,
    cents: order.cents,
  })),
};

function reconcile(batch) {
  const payments = batches[batch];
  if (!payments) throw new Error(`未知批次 ${batch}`);

  const paymentByOrder = new Map(payments.map(payment => [payment.orderId, payment]));
  const rows = orders.map(order => {
    const payment = paymentByOrder.get(order.id);
    const paid = payment?.cents ?? 0;
    const difference = order.cents - paid;
    return {
      orderId: order.id,
      item: order.item,
      expected: order.cents,
      paid,
      difference,
      paymentRef: payment?.ref ?? null,
      status: !payment ? '缺付款流水' : difference ? '金额不符' : '一致',
    };
  });

  return {
    batch,
    orderCount: orders.length,
    paymentCount: payments.length,
    mismatchCount: rows.filter(row => row.status !== '一致').length,
    expected: rows.reduce((total, row) => total + row.expected, 0),
    paid: rows.reduce((total, row) => total + row.paid, 0),
    difference: rows.reduce((total, row) => total + row.difference, 0),
    rows,
  };
}

if (typeof module !== 'undefined') module.exports = { reconcile };
