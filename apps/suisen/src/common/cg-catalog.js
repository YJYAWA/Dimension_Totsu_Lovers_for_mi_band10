// Generated for DTL port.
const ITEMS = [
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
    "id": "ev004d01",
    "title": "EV004D01",
    "src": "/common/ev/EV004D01.jpg",
    "size": null
  },
  {
    "id": "ev005a01",
    "title": "EV005A01",
    "src": "/common/ev/EV005A01.jpg",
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
    "id": "ev116c04",
    "title": "EV116C04",
    "src": "/common/ev/EV116C04.jpg",
    "size": null
  },
  {
    "id": "ev216a03",
    "title": "EV216A03",
    "src": "/common/ev/EV216A03.jpg",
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
    "id": "ev402a01",
    "title": "EV402A01",
    "src": "/common/ev/EV402A01.jpg",
    "size": null
  },
  {
    "id": "ev403a02",
    "title": "EV403A02",
    "src": "/common/ev/EV403A02.jpg",
    "size": null
  },
  {
    "id": "ev404a01",
    "title": "EV404A01",
    "src": "/common/ev/EV404A01.jpg",
    "size": null
  },
  {
    "id": "ev405a01",
    "title": "EV405A01",
    "src": "/common/ev/EV405A01.jpg",
    "size": null
  },
  {
    "id": "ev406a01",
    "title": "EV406A01",
    "src": "/common/ev/EV406A01.jpg",
    "size": null
  },
  {
    "id": "ev407a01",
    "title": "EV407A01",
    "src": "/common/ev/EV407A01.jpg",
    "size": null
  },
  {
    "id": "ev408a01",
    "title": "EV408A01",
    "src": "/common/ev/EV408A01.jpg",
    "size": null
  },
  {
    "id": "ev409a05",
    "title": "EV409A05",
    "src": "/common/ev/EV409A05.jpg",
    "size": null
  },
  {
    "id": "ev409b05",
    "title": "EV409B05",
    "src": "/common/ev/EV409B05.jpg",
    "size": null
  },
  {
    "id": "ev410a01",
    "title": "EV410A01",
    "src": "/common/ev/EV410A01.jpg",
    "size": null
  },
  {
    "id": "ev411b05",
    "title": "EV411B05",
    "src": "/common/ev/EV411B05.jpg",
    "size": null
  },
  {
    "id": "ev412a01",
    "title": "EV412A01",
    "src": "/common/ev/EV412A01.jpg",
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
