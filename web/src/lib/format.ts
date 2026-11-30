const euro = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" })
const number = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 4 })
const date = new Intl.DateTimeFormat("fr-FR", { day: "2-digit", month: "2-digit", year: "numeric" })

export const formatEuro = (value: number) => euro.format(value)
export const formatNumber = (value: number) => number.format(value)
export const formatDate = (iso: string) => date.format(new Date(iso))
export const formatPercent = (value: number) =>
    `${value >= 0 ? "+" : ""}${value.toLocaleString("fr-FR", { maximumFractionDigits: 2 })} %`
