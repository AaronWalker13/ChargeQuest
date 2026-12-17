const byId = id => document.getElementById(id);
const stations = Object.keys(demo.miles);
const destination = stations.at(-1);
const miles = demo.miles[destination];
byId("distance").textContent = miles + " miles";

for (const [name, car] of Object.entries(demo.vehicles)) {
  byId("cars").insertAdjacentHTML("beforeend", `
    <label><input type="radio" name="vehicle" value="${name}">
      ${name}<small>${car.capacity_kwh} kWh · ${car.max_charge_kw} kW</small>
    </label>`);
}

for (const [id, label] of [["start", "Starting charge"], ["reserve", "Arrival reserve"]]) {
  byId("controls").insertAdjacentHTML("beforeend", `
    <div class="slider">
      <div class="row"><label for="${id}">${label}</label><output for="${id}" id="${id}Value"></output></div>
      <input type="range" id="${id}" min="0" step="1">
      <div class="row limits"><span>0%</span><span>100%</span></div>
    </div>`);
}

const start = byId("start"), reserve = byId("reserve");
function scenario(energy) {
  document.querySelector('[value="Tourer"]').checked = true;
  start.max = reserve.max = demo.vehicles.Tourer.capacity_kwh;
  start.value = energy;
  reserve.value = 6;
  render();
}

function render() {
  const vehicle = demo.vehicles[document.querySelector(":checked").value];
  const capacity = vehicle.capacity_kwh;
  const percent = energy => Math.round(100 * energy / capacity) + "%";
  for (const input of [start, reserve]) {
    const fraction = input.value / input.max;
    input.max = capacity;
    input.value = Math.round(capacity * fraction);
    input.style.setProperty("--fill", percent(input.value));
    input.setAttribute("aria-valuetext", percent(input.value) + ", " + input.value + " kWh");
    byId(input.id + "Value").innerHTML = `<small>${input.value} kWh</small> ${percent(input.value)}`;
  }

  const plan = vehicle.plans[start.value + ":" + reserve.value];
  byId("timeline").replaceChildren();
  byId("time").classList.toggle("empty", !plan);
  if (!plan) {
    byId("time").textContent = "No feasible route.";
    byId("summary").textContent = "Raise starting charge or lower the reserve.";
    for (const id of ["driving", "charging", "count"]) byId(id).textContent = "—";
    byId("note").textContent = "No combination of stops keeps the requested reserve on every arrival.";
    return;
  }
  const stops = Object.values(plan.stops);
  const charging = stops.reduce((sum, stop) => sum + stop[2], 0);
  const seconds = Math.round(plan.minutes * 60);
  const remainder = seconds % 60;
  byId("time").innerHTML = `${Math.floor(seconds / 3600)}<small>h</small> ${Math.floor(seconds / 60) % 60}<small>m</small>` +
    (remainder ? ` <small>${remainder}s</small>` : "");
  byId("summary").textContent = stations[0] + " → " + destination;
  byId("driving").textContent = Math.round(plan.minutes - charging) + " min";
  byId("charging").textContent = Number(charging.toFixed(1)) + " min";
  byId("count").textContent = stops.filter(s => s[2] > 0).length;

  for (const name of stations) {
    const stop = plan.stops[name];
    const power = demo.power[name];
    const item = document.createElement("li");
    const active = stop && stop[2] > 0;
    item.className = active ? "charge" : power ? "skip" : "";
    const bolt = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" d="M14 1 4 14h7l-1 9 10-13h-7z"/></svg>';
    item.innerHTML = `<span class="marker">${active ? bolt : ""}</span>
      <div><b>${name}</b><small>${demo.miles[name]} mi${power ? " · " + power + " kW" : ""}</small></div>
      <div class="energy">${active ? percent(stop[0]) + " → " + percent(stop[1]) :
        power ? "Skipped" : (name === destination ? "Arrive " : "Start ") + percent(stop[0])}
      ${active ? "<small>+" + Number(stop[2].toFixed(1)) + " min</small>" : ""}</div>`;
    byId("timeline").append(item);
  }
  byId("note").textContent = "Charging power halves at 80%. Each drive must leave at least " +
    reserve.value + " kWh on arrival, including at " + destination + ".";
}

byId("reset").onclick = () => scenario(45);
byId("example").onclick = () => scenario(30);
document.querySelector(".settings").oninput = render;
scenario(45);
