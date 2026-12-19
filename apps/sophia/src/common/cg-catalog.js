// Generated for DTL port.
const ITEMS = [
  {
    "id": "ev001a01",
    "title": "EV001A01",
    "src": "/common/ev/EV001A01.jpg",
    "size": null
  },
  {
    "id": "ev004a01",
    "title": "EV004A01",
    "src": "/common/ev/EV004A01.jpg",
    "size": null
  },
  {
    "id": "ev004b01",
    "title": "EV004B01",
    "src": "/common/ev/EV004B01.jpg",
    "size": null
  },
  {
    "id": "ev004c01",
    "title": "EV004C01",
    "src": "/common/ev/EV004C01.jpg",
    "size": null
  },
  {
    "id": "ev101b01",
    "title": "EV101B01",
    "src": "/common/ev/EV101B01.jpg",
    "size": null
  },
  {
    "id": "ev101e01",
    "title": "EV101E01",
    "src": "/common/ev/EV101E01.jpg",
    "size": null
  },
  {
    "id": "ev102a01",
    "title": "EV102A01",
    "src": "/common/ev/EV102A01.jpg",
    "size": null
  },
  {
    "id": "ev103a01",
    "title": "EV103A01",
    "src": "/common/ev/EV103A01.jpg",
    "size": null
  },
  {
    "id": "ev103b03",
    "title": "EV103B03",
    "src": "/common/ev/EV103B03.jpg",
    "size": null
  },
  {
    "id": "ev103d01",
    "title": "EV103D01",
    "src": "/common/ev/EV103D01.jpg",
    "size": null
  },
  {
    "id": "ev104a01",
    "title": "EV104A01",
    "src": "/common/ev/EV104A01.jpg",
    "size": null
  },
  {
    "id": "ev105a01",
    "title": "EV105A01",
    "src": "/common/ev/EV105A01.jpg",
    "size": null
  },
  {
    "id": "ev105b01",
    "title": "EV105B01",
    "src": "/common/ev/EV105B01.jpg",
    "size": null
  },
  {
    "id": "ev105c03",
    "title": "EV105C03",
    "src": "/common/ev/EV105C03.jpg",
    "size": null
  },
  {
    "id": "ev116a01",
    "title": "EV116A01",
    "src": "/common/ev/EV116A01.jpg",
    "size": null
  },
  {
    "id": "ev301a01",
    "title": "EV301A01",
    "src": "/common/ev/EV301A01.jpg",
    "size": null
  },
  {
    "id": "ev302a01",
    "title": "EV302A01",
    "src": "/common/ev/EV302A01.jpg",
    "size": null
  },
  {
    "id": "ev303a01",
    "title": "EV303A01",
    "src": "/common/ev/EV303A01.jpg",
    "size": null
  },
  {
    "id": "ev304a01",
    "title": "EV304A01",
    "src": "/common/ev/EV304A01.jpg",
    "size": null
  },
  {
    "id": "ev305a01",
    "title": "EV305A01",
    "src": "/common/ev/EV305A01.jpg",
    "size": null
  },
  {
    "id": "ev306a01",
    "title": "EV306A01",
    "src": "/common/ev/EV306A01.jpg",
    "size": null
  },
  {
    "id": "ev307a01",
    "title": "EV307A01",
    "src": "/common/ev/EV307A01.jpg",
    "size": null
  },
  {
    "id": "ev308a01",
    "title": "EV308A01",
    "src": "/common/ev/EV308A01.jpg",
    "size": null
  },
  {
    "id": "ev309a04",
    "title": "EV309A04",
    "src": "/common/ev/EV309A04.jpg",
    "size": null
  },
  {
    "id": "ev310a01",
    "title": "EV310A01",
    "src": "/common/ev/EV310A01.jpg",
    "size": null
  },
  {
    "id": "ev311a01",
    "title": "EV311A01",
    "src": "/common/ev/EV311A01.jpg",
    "size": null
  },
  {
    "id": "ev313b01",
    "title": "EV313B01",
    "src": "/common/ev/EV313B01.jpg",
    "size": null
  },
  {
    "id": "ev315a01",
    "title": "EV315A01",
    "src": "/common/ev/EV315A01.jpg",
    "size": null
  },
  {
    "id": "ev315b01",
    "title": "EV315B01",
    "src": "/common/ev/EV315B01.jpg",
    "size": null
  },
  {
    "id": "ev316a01",
    "title": "EV316A01",
    "src": "/common/ev/EV316A01.jpg",
    "size": null
  },
  {
    "id": "ev316c01",
    "title": "EV316C01",
    "src": "/common/ev/EV316C01.jpg",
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
    "id": "ev410a01",
    "title": "EV410A01",
    "src": "/common/ev/EV410A01.jpg",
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
