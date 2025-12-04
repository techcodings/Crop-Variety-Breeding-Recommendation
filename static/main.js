const varList = document.getElementById('varList');
const locSelect = document.getElementById('locSelect');
const cropSelect = document.getElementById('cropSelect');
const getRecBtn = document.getElementById('getRec');
let yieldChart = null;
let suitChart = null;

function fetchVarieties() {
  fetch('/api/varieties')
    .then(r => r.json())
    .then(p => {
      const vars = p.varieties || [];
      varList.innerHTML = '';

      vars.forEach(v => {
        const li = document.createElement('li');
        li.innerHTML = `
          <b>${v.name}</b>
          <span style="display:block;font-size:0.8rem;color:#8fb569;margin-top:4px;">
            Yield: ${v.expected_yield} t/ha · Disease resistance: ${v.disease_resistance}
          </span>
        `;
        varList.appendChild(li);
      });

      // locations
      locSelect.innerHTML = '';
      (p.locations || []).forEach(loc => {
        const opt = document.createElement('option');
        opt.value = loc.id;
        opt.text = loc.name;
        locSelect.appendChild(opt);
      });

      // preferred varieties (multi-select)
      const pref = document.getElementById('prefSelect');
      pref.innerHTML = '';
      vars.forEach(v => {
        const o = document.createElement('option');
        o.value = v.name;
        o.text = v.name;
        pref.appendChild(o);
      });
    })
    .catch(err => console.error('Fetch varieties error:', err));
}

function renderYield(labels, datasets) {
  const ctx = document.getElementById('yieldChart').getContext('2d');
  if (yieldChart) yieldChart.destroy();

  // style dataset
  const styledDatasets = datasets.map(d => ({
    ...d,
    backgroundColor: 'rgba(190, 242, 45, 0.55)',
    borderColor: 'rgba(244, 255, 78, 0.9)',
    borderWidth: 1.6
  }));

  yieldChart = new Chart(ctx, {
    type: 'bar',
    data: { labels, datasets: styledDatasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            color: '#d4f7a6'
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: { color: '#d4f7a6' },
          grid: { color: '#122112' }
        },
        x: {
          ticks: {
            color: '#8fb569',
            maxRotation: 45,
            minRotation: 45
          },
          grid: { display: false }
        }
      }
    }
  });
}

function renderSuit(labels, datasets) {
  const ctx = document.getElementById('suitChart').getContext('2d');
  if (suitChart) suitChart.destroy();

  const styled = datasets.map(d => ({
    ...d,
    backgroundColor: 'rgba(190, 242, 45, 0.18)',
    borderColor: 'rgba(190, 242, 45, 0.9)',
    borderWidth: 1.6,
    pointBackgroundColor: '#f4ff4e'
  }));

  suitChart = new Chart(ctx, {
    type: 'radar',
    data: { labels, datasets: styled },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: { color: '#d4f7a6' }
        }
      },
      scales: {
        r: {
          beginAtZero: true,
          grid: { color: '#122112' },
          angleLines: { color: '#122112' },
          pointLabels: { color: '#d4f7a6' },
          ticks: { display: false }
        }
      }
    }
  });
}

getRecBtn.addEventListener('click', async () => {
  const prefSelect = document.getElementById('prefSelect');
  const preferred = Array.from(prefSelect.selectedOptions).map(o => o.value);

  const payload = {
    crop: cropSelect.value,
    location_id: parseInt(locSelect.value, 10),
    preferred
  };

  const target = parseFloat(document.getElementById('targetYield').value || 0);
  if (target > 0) payload.target_yield = target;

  const sowDate = document.getElementById('sowDate').value;
  if (sowDate) payload.sowing_date = sowDate;

  const diseases = Array.from(
    document.querySelectorAll('.disease:checked')
  ).map(i => i.value);
  if (diseases.length) payload.disease_concerns = diseases;

  // optional soil upload
  const fileInput = document.getElementById('soilFile');
  if (fileInput && fileInput.files && fileInput.files.length > 0) {
    const form = new FormData();
    form.append('file', fileInput.files[0]);
    try {
      const up = await fetch('/api/upload_soil', { method: 'POST', body: form });
      const upj = await up.json();
      if (up.status === 201) payload.soil_file = upj.filename || 'uploaded';
    } catch (e) {
      console.warn('Soil upload failed', e);
    }
  }

  fetch('/api/recommend', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
    .then(r => r.json())
    .then(res => {
      const recs = res.recommendations || [];
      const box = document.getElementById('recBox');
      box.innerHTML = '';
      box.classList.remove('empty-state');

      if (!recs.length) {
        box.classList.add('empty-state');
        box.innerText = 'No recommendations found';
        return;
      }

      const labels = recs.map(r => r.variety);
      const yields = recs.map(r => r.expected_yield);
      const disease = recs.map(r => r.disease_resistance_score);

      renderYield(labels, [
        { label: 'Expected yield (t/ha)', data: yields }
      ]);

      renderSuit(
        ['Disease Resistance', 'Climate Suitability', 'Soil Suitability'],
        [
          {
            label: 'Suitability Score',
            data: disease.map(
              (d, i) =>
                d +
                recs[i].climate_suitability_score +
                recs[i].soil_suitability_score
            )
          }
        ]
      );

      recs.forEach(r => {
        const el = document.createElement('div');
        el.innerHTML = `
          <b>${r.variety}</b>
          <div style="color:#8fb569;font-size:0.82rem;margin-top:6px;line-height:1.5;">
            <div>Expected yield: <strong>${r.expected_yield}</strong> t/ha</div>
            <div>Disease resistance: <strong>${r.disease_resistance_score}</strong></div>
            <div>Climate suitability: <strong>${r.climate_suitability_score}</strong></div>
          </div>
        `;
        box.appendChild(el);
      });
    })
    .catch(err => console.error('Recommend error:', err));
});

fetchVarieties();
