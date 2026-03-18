document.addEventListener('DOMContentLoaded', ()=>{
	const listEl = document.getElementById('assignments-list')
	const template = document.getElementById('assignment-template')
	const stats = {
		total: document.getElementById('stat-total'),
		available: document.getElementById('stat-available'),
		claimed: document.getElementById('stat-claimed'),
		completed: document.getElementById('stat-completed'),
	}

	async function fetchAssignments(){
		const res = await fetch('/api/volunteer/assignments')
		if(!res.ok) return []
		return res.json()
	}

	function renderStats(items){
		stats.total.textContent = items.length
		stats.available.textContent = items.filter(i=>i.status==='available').length
		stats.claimed.textContent = items.filter(i=>i.status==='claimed').length
		stats.completed.textContent = items.filter(i=>i.status==='completed').length
	}

	function createCard(item){
		const node = template.content.cloneNode(true)
		const card = node.querySelector('.assignment-card')
		card.dataset.id = item.id
		card.querySelector('.donor').textContent = item.donor
		card.querySelector('.distance').textContent = (item.distance_km? item.distance_km + ' km':'')
		card.querySelector('.pickup-time').textContent = 'Pickup: ' + item.pickup_time
		card.querySelector('.address').textContent = item.address
		card.querySelector('.details').textContent = item.details

		const claimBtn = node.querySelector('.claim-btn')
		const completeBtn = node.querySelector('.complete-btn')

		if(item.status !== 'available') claimBtn.disabled = true
		if(item.status === 'completed'){ completeBtn.disabled = true; claimBtn.disabled = true; card.style.opacity = 0.7 }

		claimBtn.addEventListener('click', async ()=>{
			claimBtn.disabled = true
			const r = await fetch('/api/volunteer/claim',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({donation_id:item.id})})
			if(r.ok) await refresh()
			else claimBtn.disabled = false
		})

		completeBtn.addEventListener('click', async ()=>{
			completeBtn.disabled = true
			const r = await fetch('/api/volunteer/complete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({donation_id:item.id})})
			if(r.ok) await refresh()
			else completeBtn.disabled = false
		})

		return node
	}

	async function refresh(){
		listEl.innerHTML = ''
		const items = await fetchAssignments()
		renderStats(items)
		items.sort((a,b)=> (a.status===b.status)? a.id-b.id : (a.status==='available'?-1:1))
		items.forEach(it=> listEl.appendChild(createCard(it)))
	}

	refresh().catch(err=> console.error(err))
})


