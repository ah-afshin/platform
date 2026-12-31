const date = new Intl.DateTimeFormat("fa-IR-u-ca-persian", {
  timeZone: "Asia/Tehran",
  year: "numeric",
  month: "long",
  day: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
});

export function tehranDate(value: string): string {
  return `${date.format(new Date(value))} (به وقت تهران)`;
}

export function rialPrice(value: string): string {
  return `${new Intl.NumberFormat("fa-IR").format(BigInt(value))} ریال`;
}
