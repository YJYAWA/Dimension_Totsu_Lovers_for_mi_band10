// Generated for DTL port.
const ITEMS = [
  {
    "id": "ev004a01",
    "title": "EV004A01",
    "src": "/common/ev/EV004A01.jpg",
    "size": null
  },
  {
    "id": "ev102b01",
    "title": "EV102B01",
    "src": "/common/ev/EV102B01.jpg",
    "size": null
  },
  {
    "id": "ev105c01",
    "title": "EV105C01",
    "src": "/common/ev/EV105C01.jpg",
    "size": null
  },
  {
    "id": "ev105e01",
    "title": "EV105E01",
    "src": "/common/ev/EV105E01.jpg",
    "size": null
  },
  {
    "id": "ev114a01",
    "title": "EV114A01",
    "src": "/common/ev/EV114A01.jpg",
    "size": null
  },
  {
    "id": "ev114b01",
    "title": "EV114B01",
    "src": "/common/ev/EV114B01.jpg",
    "size": null
  },
  {
    "id": "ev115a01",
    "title": "EV115A01",
    "src": "/common/ev/EV115A01.jpg",
    "size": null
  },
  {
    "id": "ev115b01",
    "title": "EV115B01",
    "src": "/common/ev/EV115B01.jpg",
    "size": null
  },
  {
    "id": "ev116b01",
    "title": "EV116B01",
    "src": "/common/ev/EV116B01.jpg",
    "size": null
  },
  {
    "id": "ev116c02",
    "title": "EV116C02",
    "src": "/common/ev/EV116C02.jpg",
    "size": null
  },
  {
    "id": "ev201a01",
    "title": "EV201A01",
    "src": "/common/ev/EV201A01.jpg",
    "size": null
  },
  {
    "id": "ev213a03",
    "title": "EV213A03",
    "src": "/common/ev/EV213A03.jpg",
    "size": null
  },
  {
    "id": "ev214a01",
    "title": "EV214A01",
    "src": "/common/ev/EV214A01.jpg",
    "size": null
  },
  {
    "id": "ev215a02",
    "title": "EV215A02",
    "src": "/common/ev/EV215A02.jpg",
    "size": null
  },
  {
    "id": "ev302b01",
    "title": "EV302B01",
    "src": "/common/ev/EV302B01.jpg",
    "size": null
  },
  {
    "id": "ev309b04",
    "title": "EV309B04",
    "src": "/common/ev/EV309B04.jpg",
    "size": null
  },
  {
    "id": "ev316e02",
    "title": "EV316E02",
    "src": "/common/ev/EV316E02.jpg",
    "size": null
  },
  {
    "id": "ev401a01",
    "title": "EV401A01",
    "src": "/common/ev/EV401A01.jpg",
    "size": null
  },
  {
    "id": "ev413a01",
    "title": "EV413A01",
    "src": "/common/ev/EV413A01.jpg",
    "size": null
  },
  {
    "id": "ev414a01",
    "title": "EV414A01",
    "src": "/common/ev/EV414A01.jpg",
    "size": null
  },
  {
    "id": "ev416a05",
    "title": "EV416A05",
    "src": "/common/ev/EV416A05.jpg",
    "size": null
  }
]
const GROUP = { id: 'all', title: '全部CG' }
export function getCgGroups() {
  return [{ id: GROUP.id, title: GROUP.title, items: ITEMS.map((it) => ({ id: it.id, title: it.title, src: it.src, size: it.size })) }]
}
export function getCgGroup(groupId) {
  return getCgGroups().find((g) => g.id === groupId) || null
}
export function getCgItem(groupId, index) {
  const group = getCgGroup(groupId)
  const i = Number(index)
  return group && Number.isInteger(i) && group.items[i] ? group.items[i] : null
}
export default { getCgGroups, getCgGroup, getCgItem }
