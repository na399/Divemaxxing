-- Create the DuckWorth Dive from SQL.
-- Run after loading data, creating embeddings, creating marts, and creating macros.
-- Dives functions execute server-side on MotherDuck and are public preview.

SELECT id, title, current_version, created_at
FROM MD_CREATE_DIVE(
  title = 'DuckWorth',
  description = 'A semantic sales lens powered by MotherDuck: find products by meaning, measure what they are worth.',
  content = 'import { useMemo, useState } from "react";
import { useSQLQuery, useDiveState } from "@motherduck/react-sql-query";
import * as d3 from "d3";

export const REQUIRED_DATABASES = [
  { type: "share", path: "md:_share/duckworth/ad1289be-41fa-4c9f-84ef-0c9d3ec6ba68", alias: "duckworth" }
];

const START_MONTH = "2025-01-01";
const END_MONTH = "2026-05-01";
const PRESETS = [
  { id: "baby_bath", label: "Baby bath", query: "cute duck gifts for baby bath time", threshold: 0.75 },
  { id: "nursery", label: "Nursery", query: "duck-themed nursery decor and soft baby room accessories", threshold: 0.61 },
  { id: "peking", label: "Peking", query: "Peking duck dinner products sauce pancake kit and servingware", threshold: 0.65 },
  { id: "party", label: "Party", query: "rubber duck party favors balloons cupcake toppers and shower games", threshold: 0.64 },
  { id: "kitchen", label: "Kitchen", query: "duck kitchen gifts mugs cookie cutters aprons and tea towels", threshold: 0.57 },
  { id: "rainy", label: "Rain", query: "duck apparel for rainy days socks rain boots umbrellas and raincoats", threshold: 0.55 },
  { id: "mallard_decor", label: "Mallard", query: "mallard home decor ceramic ducks bathroom prints and desk figurines", threshold: 0.72 },
  { id: "office", label: "Office", query: "funny duck office gifts stationery desk calendar notebook and sticky notes", threshold: 0.69 },
];

const STORY_STEPS = [
  { number: "1", label: "Search", detail: "choose a product search" },
  { number: "2", label: "Worth", detail: "measure sales value" },
  { number: "3", label: "Semantic Lake", detail: "see product drivers" },
  { number: "4", label: "Shelf", detail: "inspect product rows" },
];

const DUCK_PNGS = {
  float: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAALQAAAC0CAYAAAA9zQYyAAAFXklEQVR42u3dO28cVRiA4ZkVBUIgJOpYaSJFojU0dBS0UFPwC8zPCb8gRWpoKdy5gbSWItEgUyMhI0S3VAn2yuuZ2bmc7zvneaVIUS7e9czjs2cue7brJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSRtfbBDl78vTZfuy//eP333qglRZwy8CBbghyC7CBbhByzbCBbhhyjbCBTgr55vV3o//t2fnLZmADnQjzFMRzcWdFDXQCzEtAPgV2RtRAB8a8BuSpsLOhBjog5i0gT4GdCfUOLZiHHrfkmRegYW4aNdBBKo052vMAOvHoHA3RseeTYZQG2ohY1UgNdAOXtFv6PoBucBQ8O3/57ldto/R7WLUzqj0E+O2fTcH75OmzfdRz00Zoc9SqRmmgG2loejH1jjygTTd8X0CbbkR6vjfffxgetYPChn6IHptWjP0hO0R99uI+6tIHi0Br3g/KI8BL4Aa6wanO3ZF66enPXeAlRm+gzeGLjN5rAQdaIaYnSwEHunO6LhrwObCBhrdoZy/+XnSE9p7CQoAznYu+dxB5MKrOhbz0PNoIbRROOxoDDXKViE05NoB88/Pz/3fqV2/STjsOry6OmXJsjdgIvTDku3iP/f0x1EZioGMsljiAeOzoF3mUHnNL6VoHd0BvsVjiDMQ1jdJRRmNz6AKQ70FINJfOujRYD/P6kLOhPoY5wxp3O5gfhrwG5gxvgcr+Vqwe5nVH5CmjdOmRuoYVSHcwb4t56LFKjZC1LKfbw9xtPr0YM1Jb8Bzo6YskFoI8BbWPpAA6DeYpqH1oENApME9F7WPdgE4B+lTYnQ/fbAN0RsxRYGdGvYM5Zltc3Dn29TPfA963Arok5tvL8T4++rJffcQ+3BYPfW0HhUbnkwBvAXzoez/2tZy2a3h0XhLxVNxrzdkzgnY/dALIh4+1JuzO+tBtvqH19nK/KeYSj53x4LD6m5PWmG6Ugrzm88h0BsiUozLIpiENgF775XEO5inYTn2c28v9Kqgjf+JVV/NZjjXPbkxFtiSsrR87+9kOU44u9mm1t18z4nQH6ErnzVvMX4dgm0N3PgUrC+ahx4MZ6PBX7sY+LsymHIu8zJeGBDLQi+BxcAa0aYbMoSWgu1jvz7O9gO5afXOn7Qq01B5o0462ttPOy6Nq2p6mHDLl8HJq+wDtZdJ2BNooZLsAfXR0gbreBWaqH6Ghbg9ztaAvrq73F1fXbotrsL4WwMf+7sdvv+5qXodiydH5m1c/vfv9D198arHGCIChno/5obIA72tFPBZ1K7AfO3YYwpwJd18zYqiXxxwdd1874tZRr4k5Iu6+BciHG3rMZ33XfsFkacxRYPc1QZ6yIceshZcR9pjz7I+day61P9KDXmLDzd1gYxd4zAB77AWjqRdOIuyn0KDnbKC1Nkxm2GtBzrT/ioE+ZWNs9dM9dTnekrinXr5f63J2xP3ZR8Rc8qDilHWmt8B9yj0oW96XEWX/9pG+2UjnNOcuoD4H+dwbqEreYFR6X/cRvsHIV54yfXBOpDvlSu33oiN0phtgIsOOfMvnEOylDRSbY2W9mysK7kz3LW85oBU7bRcR9CfPzz875f998O9fv6z93P55/+PPp/6fP9+8/jUi6PQHhTWg3RL5KXijY7+4ut5Xdx66Vry1FGVEBxpgwGsBDTHcVYAGGewqQIMMdlfLMgYw2xfVgIbZPrG2nTrL6UpAO7p2YAg01DB3zkM7SATZlUK5Ugg3xO7lABxgoCGHF2jYnRUCuhL4Tl9KkiRJkiRJkiRJkiRJkiRJkiRJkiRJkiRJkprtP1/bGfcdKeLeAAAAAElFTkSuQmCC",
  captain: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAALQAAAC0CAYAAAA9zQYyAAAFnElEQVR42u3dPY4UVxSG4arWBAiBkBwzIkEaOQYWQOAlEHoH5KyBnB04ZAkOWAAmtkZygsaxJYSFyMaBjdVud89UddfPOfc8b9zq+um3vzp16ta9XQcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIB/6Z2C2Dx89Ph67m38/vG3Zjw4o0xsmS9evJ5/Q29fXbcitYQOnMqLyPwPl29fNZHWhK6ayjeInVnqDYXIvM3Fi9eL1O0SusDN3toy7ytBst08SuggRJI54v5IaDd+JW8YCd1wf7kr2K/Wh46Sgpe/xiuDLr7X5QAIDRAaIDQIDRAa6LTtCpOxRSahAUIDhIYaGlG5+vDjJN9z/uSnrvX3DA1O6mIOTJpK4lPkzig1oYPJPLfIY8XOJrUaurDMQ7aZbZirhA4g8xoij03rLEktock8aF+yJDWhG+hetL5PhE6QzpHFObRvGVKa0GRuSmpCu6Q3VX54Ulj0re7djsYYeR8+ehx2ckcJXTDx9rXnDrXssqU0oYul80295jFjPaIeI6ELpfMQYfd9JlNKExqd8dAAoevWz9mfvh06hoh1NKHV8aM+c/XyXmip9aELSn1qi25X6vM3/5V6zR41oUl9clkUSXBCKz+m/+4VBSc05v/zLCg4odGU4IRGWMGPEZvQCMH5mz8nSWgvyXYerowZB7KbplOJPFUdLaGRNo0JjSYlVnKsNPY5a9mx/RBmbMkxdUkhoS2Y2WwaS+gAEmdL6f89Ij+Q0GtKLKElcdguhYQOKPLVzxd//9g/XKZO6b2vY728FyaNCT2DyN/kPShFUqmzTtzYE3mcyLcJ3ILUh2TOMAPpGZnnkXioONGkHjOVgYQuLPKhlDY/NKHnX99krkS+Qeo1xW5pWYqezPOLHFnq1tZY6cm8jMhjpLYKFqHTyDxGausUEjqFzMeKPVbwYzoWWUUuIfTBGfQDiHyq1HOQXeamhc4iczSxJTSZmxM7s9Q9mWvJvXseDn1/VqkNHw3OUAEj3/hKaOkc4iqQMaU31RIObZ+jjYH5aOmcnkmeefj8brwL95/3q56rKP3w8kKvnSTHyDv0e9aUPPoim83eFO6demvmdJ5K4mgJvi+lMwmtbZdA5N1tr53ahCYysTtdjjDlRiSZ596vfecuU7dDQicUWVoTenGZjxHslG1+fndNakLH6iHvfsfY/SA1oU+SeW55tr9/6H5Vl9rSyEdIev95v7g0a2yT0AWkXluq27av5MBBMbYv85FE+bYvUfdPQgeWOoMoZO6M5UDX5FgOCQ0lB0DoopO3OGeE7irO+OPcElpKO1ftCi2lndMSN4VSutY52lRIFFLXmGRG2w6dtp2Uls6EJjWZCU1qMncmPO9yrbESpZvRSttzU7mXWimtK8hcpstRXeoqMltJtvES5LY/a4tPV6313aDYQ646rQ4V6E3k3Y7YQ8unlse99Gaozy82kQl99ESEUeQeezNbZTSiIZcnzrC5lODHdmOqDasl9BbfXTx5evfrp/fdymu7TNFK/HLnwbM/Lj/80pnGoH1ph3xuCrHX4MudB8+GfK5V2Xvy5pd7qMQVJO8JnFPuqSRuTfCexDkEX0LgFuTuiRxP8rXlzSx2T2S0JPammsxZuxfRjitqsPSVZY58aT/mmNY4nmhJXfqt77tfP73Pmtj79r3Vqw+hR1ySW0hpJBS64mPc7ohOyJIpHfE32VS4s5bOdQKmrzwmo7WbwiWOSx96ZbFbT+elji9LyXfW0qVvV26lhrEcXYVB+60JPdUft4Ub7zMyS9/OeOi8r1Pd9EpS5nEi+1K64qoGpYSe6gdeW/x96Tr3MSs5GpXZQ57Ok0J0q83fd+zb7IQuks5QQ68udiWht4/dH9nkMY4ZAAAAAAAAAAAAAAAAAAAAAAAAAAAgAX8BE2tBFHokT1oAAAAASUVORK5CYII=",
  sparkle: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAALQAAAC0CAYAAAA9zQYyAAAFVElEQVR42u3dQWocRxSH8e5BixAMgSxDRDYBHcDJEbzMEXwB4+OYXCBH8NJHSHQAgTdmTJaBQAjZKSsZWUyPu3u6q96r+n2gheXRTKvn039evaruGgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACUZHQKsCX39/d/fpJrHL8r/foHbwFagtAgNEBowKAQWQaAs4XbeaB4ZRQNJQcQlCunAKvr1ROfkPrQAKEBQkMNjUh8/8OP93Mf+/HD+1Efesjb3yzd74wkL8kJ3ZXIPYlN6E4k7kXu0UxhvzK3KDWhE4l8vH05+7HXz3/rUmxCB5Z5icBbCZ5dakIHE3lLiS+RO6vYhA4icwmRl4qdUWozhZ3KPOd1IwxYJXQimWuJvDStMyX1IeOSxYevzKkdSeaIx6PkSJTOUeWZOq5MpQehydyU1IQmc1NSWz7aYY36dAB46tiOty9XzTZK6I7XLEfpZiwRN/rvR+iO0vmcuKf+L2Png9CdpPOcFJ6b1JF/T0Lr7zZ1/ITG4KpvgND91c+RPq7nHMvUY059P2odTWj1/OI/vuPrZ5+kfvgaTKygltRzJlbmSv3A9ZvPpa61Qo/Qknqb5zwjeEm5CY19/mgeCV4yvQmNonLvLTih0ZTghEZYwdeITWiE4frNPxcntF2whn4mVzZbP/0kUbeQeKtaWkKjWhLv0fEgNFKVFEqOTm7vVXId9ZKSY880ltANX1rVYxpL6IoCZ0zpqStYphK6dBpLaCmcaoAnoYNLnCmlz11feHz9rFpJQeidRT6+uzktxIu7tFJPyfzxw/vx4bxFvYHjSOTLxD0rRkKpz8k8uJ1uXpHXCJxd6uwydzMonL2nyUYSz5Uny/2hBzc8J/KclI6Q1q1tSzF2PYNXMpEDSt3iHitjl3uaFBR5idR2wSL0sj1NKom8Rmz7FBI6hcxLpbaTbHCh99rFKpPMl4o92Ou7baEnt4AILHIUqVuSuQmhs8tcU+7WZE4vdGsy1xBbQl8g8JxNNcm8jeSnzsPUz6uhgwrdssx7/lG0JPTBGma0dD6vSuzNXaJtVzWd375a93O//Fr8UI/vbkK0Cq22i5QmawX+0vNUEPzxeTWxUqHLUa123kriIOndai19JZ0DSTz12oWSu4WUHtPfO26PdK4pcsHUbjGlbRqUReboxyahg80KZpNlg7RucaJlVG5sJPNSwWq8ZgdlhzsnrRFri1r21HMsPZa3r6q2+gidWeYS4jx+jbnHRmpCR5/N++x1vyQ2mQddjrkyRJDl3DGQWUKflCLQFPSstA50fHutzZHQlwqTJe2ksoRuRhYyt53QLS+DdP4aF7rFCzqdZwkNtF1DX7+4cy1hgXJjzrWhU48p2f04+DhES+f3YHAjnZUclVPEVd/l03mqbDCxInWcJ0KrpZ3PDtt2Utr5ObSWKqTu53Kr5hKa1GRuckuKHu9ESubG91jJuiVFjXq55UH1oYeRem8lSK8yN9flIHXfMtt4s6OWXC+9e1sjd9Bb7mkiyub1ScWeW0L1Nqs62nIhl9hEJvSqe0tHknvpgLbntS6jDXLiCb62I/PvV9/8/Pjff93d/kHoxvn25vlPwzAMX//39+9D5c2KtmolPhV5Dq3KPvYg7zm2ErsGa0RuXfKxN4Gzy721xK0JPvYucQa5S0qcXe6RyPEEjyBwVrFHItcTPbK4WcUeyYyWpD6QGS29J+5th8F6aIDQmv5qaEKT2nsx6ENDH5rYMFNIbhITmuAEJjTJyUvo3mV3xQpSiK99CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADolv8BTbQdpEQzuyoAAAAASUVORK5CYII=",
  sleepy: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAALQAAAC0CAYAAAA9zQYyAAAFS0lEQVR42u3dMYtcVRTA8fNeggRJECwlIU0gH2AVsQxBbLTa2sY6YJNKP4AWKzb5BluntJIlvZoPEEgTdmtBEkIsZG2csC47LzM7b+bee+7vDyFssrNz573/nnfuefedGwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACgAEOmD3P/4eOfImLvvy+vRMSnRwf77znNyCD3t/cfPv7BkeiLq0ll/igivomIz5zivhiTfq6fI+K7o4P9104xoVuPzl9ExJWjg/1fnF4pR+syX4uIHyPiK6dWhM7A9xFxeHSwf+LUhrJdggj9d0T8FhH/nPnnL48O9l851QAAAAAAhCpHWFQEWFSE6PxOoUVFiGR3Ci0qQg6hLSpCmpTDoiJki9AWFSEyle0sKgIAAAAAT6xgGTdv3zld9zUnL54PhEazAhOc0Okl7k1uQncmcnaxCd2pyFnFJnRDIh8//Xrl7721d9il2ISuWOZ1BJ5T8JalJnRlMs8p8SZytyo1oTsSuQexCV1Y5hIiryt2S1ITupDMNYi8jtitSD3SbvfUKHPN4yJ0xdG5dmmWja+mmjmhydyN1IR2OU+VfhA68e3sHj8foUW7VOMm9JajV+uVg4vGX3OUJjRCoxmA0NINaQehEbtbNrrq9x8/uP5W6sWf0KwRuxL51t7hSleLxWsWf0+9ZiH129c++r/UpdZ+EDrylgrPS71M0oui8rrpUi2CE7ojqVdOKWbI/UsJTugOpS5xM2VXghO6ozuVU2LvuiIzJfgmchPaLfjyE9hHr2aL0p5YCbXodUt556NrDSKL0Cgajbc1MSQ0mksrpBzSjlnvNK6acmw7GovQBaVoUerLthPbVTQmtCdVUqQVUo5KpG0pSk/WrM+kHCXSCkJXFHVbkHqZzCcvng83b985PX5wvYpoTOhKUoeapZ6S+ezxqbWTEqEL5b9agRG6aomPf717sSSfPwvNGgld78RuibiTwrxDau10Cb0TkS8jbwtia3jekchzS3wZqW1JQeiNZN62xJtIbdMgQlcr8lxih23d+hF6pf1MCotco9iEbnE/k8pErk3sDFIPXexnUrnIu5J7cRymfrYcmszVCj712bNKPaTd/iGJyKV+UVqVeiRz3yw7Vq2u7x7IPA8vn6x//m/cG0RqQpeX+TLytiB5BqnTCL1tmbcpcU1yXyR1S0KP1i6/W+QSMpd+71bz6THzxCaDTLseS+sT6lF0rlfkmsZma+QGo3OtIu96nC1HaX05ZpLkMhO4Td7z5ZPTqsp+ocpRT2WjlhpybbXsFiseV0Xm02rKaGd/fivpD6EblLnEpX3xnlNjlHLYp3AtIW7cG4pLs2wMZCZ008IsxlPDLxmhGxa7pSsKTApJI0IDhI5tPMBZUxuA6OBJlhZW3YnQEKE9+t/nc4aE1jciDa0c+1FEQaZjOYoUyHTMR5EFmY7hmClikFobgzHbZZDUfXdPGjPmdqTutxWYZo1ETjXxHrPPwkXrfmTW8JzIGp7bkiJnOc6WFDYNSlNXznSzyrZuCcXuUWQbbyaTe93Jb9YlBLZG7mzXrOxrYWxe34jkm5YfX1/74JOzX//57OkfhG6MD+/ufbzs/95/89fvUWGDw7nr5udFniKD5EMvAk8xt9ylWUfibIIPvUqcTe65JG5d7oHI7cq9bYlbFHsgcjuClxC4NbEHMtcle03Stij1QGZkklqjGYRGMwCh+6uJSjcITWrnQh0aRHanEO4UkpvEhCY4gQlNcvISmuyqQoRuUXzlSwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAt/wL4Kz4otLBbzcAAAAASUVORK5CYII=",
};

function sqlString(value) {
  const text = String(value ?? "").slice(0, 500);
  return `''${text.replaceAll("''", "''''")}''`;
}

function asNumber(value, fallback = 0) {
  const n = Number(value);
  return Number.isFinite(n) ? n : fallback;
}

function money(value) {
  const n = asNumber(value);
  if (Math.abs(n) >= 1_000_000) return `$${(n / 1_000_000).toFixed(2)}M`;
  if (Math.abs(n) >= 1_000) return `$${(n / 1_000).toFixed(1)}K`;
  return `$${n.toFixed(0)}`;
}

function compact(value) {
  const n = asNumber(value);
  if (Math.abs(n) >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (Math.abs(n) >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
  return `${Math.round(n)}`;
}

function pct(value) {
  return `${(asNumber(value) * 100).toFixed(1)}%`;
}

function sim(value) {
  return asNumber(value).toFixed(3);
}

function statusText(status) {
  if (status === "included") return "In shelf";
  if (status === "borderline") return "Edge fit";
  if (status === "nearby") return "Near miss";
  return String(status || "Outside");
}

function monthLabel(value) {
  if (!value) return "";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return String(value).slice(0, 7);
  return d.toLocaleDateString(undefined, { month: "short", year: "2-digit", timeZone: "UTC" });
}

function useRows(sql) {
  const result = useSQLQuery(sql);
  return {
    rows: Array.isArray(result?.data) ? result.data : [],
    loading: Boolean(result?.isLoading || result?.loading),
    error: result?.error,
  };
}

function Shell({ children }) {
  return (
    <div className="dw-shell">
      <style>{CSS}</style>
      <DuckDecor />
      {children}
    </div>
  );
}

function DuckFigure({ kind, className }) {
  return <img className={`dw-duck-figure ${className}`} src={DUCK_PNGS[kind]} alt="" aria-hidden="true" draggable="false" />;
}

function DuckDecor() {
  return (
    <div className="dw-duck-decor" aria-hidden="true">
      <DuckFigure kind="captain" className="duck-captain" />
      <DuckFigure kind="sparkle" className="duck-sparkle" />
      <DuckFigure kind="float" className="duck-float" />
      <DuckFigure kind="sleepy" className="duck-sleepy" />
    </div>
  );
}

function StoryRail() {
  return (
    <section className="dw-story-rail" aria-label="DuckWorth story path">
      {STORY_STEPS.map((step) => (
        <div className="dw-story-step" key={step.number}>
          <span>{step.number}</span>
          <strong>{step.label}</strong>
          <em>{step.detail}</em>
        </div>
      ))}
    </section>
  );
}

function Pill({ children, active, onClick }) {
  return (
    <button type="button" className={active ? "dw-pill active" : "dw-pill"} aria-pressed={active} onClick={onClick}>
      {children}
    </button>
  );
}

function Hero() {
  return (
    <section className="dw-hero">
      <div>
        <div className="dw-eyebrow">MotherDuck DiveMaxxing entry</div>
        <h1>DuckWorth</h1>
        <p className="dw-tagline">
          <strong>Which products match this search, and what are they worth?</strong>
          <span>Synthetic duck sales data on MotherDuck.</span>
        </p>
      </div>
      <DuckFigure kind="float" className="duck-hero" />
    </section>
  );
}

function Controls({ selectedPresetId, setSelectedPresetId, searchText, setSearchText, threshold, setThreshold, setThresholdPresetId, setSelectedProductId, loading }) {
  const choosePreset = (preset) => {
    setSelectedPresetId(preset.id);
    setSearchText(preset.query);
    setThreshold(preset.threshold);
    setThresholdPresetId(preset.id);
    setSelectedProductId(null);
  };
  const randomPreset = () => {
    const choices = PRESETS.filter((preset) => preset.id !== selectedPresetId);
    const nextPreset = choices[Math.floor(Math.random() * choices.length)] || PRESETS[0];
    choosePreset(nextPreset);
  };
  const resetSearch = () => {
    choosePreset(PRESETS[0]);
  };

  return (
    <section className="dw-panel dw-controls">
      <div className="dw-judge-cue">
        <strong>1 Search</strong>
        <span>Recommendation engine powered by Semantic Search.</span>
      </div>
      <div className="dw-chip-row">
        {PRESETS.map((p) => (
          <Pill
            key={p.id}
            active={selectedPresetId === p.id}
            onClick={() => choosePreset(p)}
          >
            {p.label}
          </Pill>
        ))}
        <button type="button" className="dw-pill dw-pill-reset" onClick={resetSearch}>Reset</button>
      </div>
      <div className="dw-control-top">
        <div
          className="dw-label dw-search-form"
          aria-busy={loading}
        >
          Search
          <div className="dw-search-shell">
            <input
              className="dw-search public-mode"
              aria-label="Selected search"
              aria-describedby="public-search-note"
              value={searchText}
              readOnly
            />
            <button className="dw-dice-button" type="button" aria-label="Pick a random preset search" onClick={randomPreset}>
              <span className="dw-dice-face" aria-hidden="true">
                <span />
                <span />
                <span />
                <span />
                <span />
              </span>
            </button>
          </div>
          <span className="dw-search-note" id="public-search-note"><b>Public gallery mode:</b> text search is locked here, so the preset searches stay reliable. In an internal MotherDuck deployment, this same box can enable live text search with `embedding()` seamlessly.</span>
        </div>
        <label className="dw-label dw-threshold">
          Shelf width <strong>{Number(threshold).toFixed(2)} minimum likeness</strong>
          <input
            type="range"
            aria-label="Shelf width minimum likeness"
            min="0"
            max="1"
            step="0.01"
            value={threshold}
            onChange={(e) => {
              setThreshold(Number(e.target.value));
              setThresholdPresetId(selectedPresetId);
              setSelectedProductId(null);
            }}
          />
          <div className="dw-threshold-copy">
            <span>broader shelf: more products, looser likeness</span>
            <span>tighter shelf: fewer products, closer likeness</span>
          </div>
        </label>
      </div>
    </section>
  );
}

function KPIBar({ kpi, loading }) {
  const hasKpi = Object.keys(kpi || {}).length > 0;
  const pendingValue = loading && !hasKpi ? "..." : null;
  const cards = [
    { label: "Products", value: pendingValue || compact(kpi.selected_products) },
    { label: "Revenue", value: pendingValue || money(kpi.revenue) },
    { label: "Margin", value: pendingValue || money(kpi.margin) },
    { label: "Margin rate", value: pendingValue || pct(kpi.margin_rate) },
    { label: "Units sold", value: pendingValue || compact(kpi.units) },
    { label: "Avg likeness", value: pendingValue || sim(kpi.avg_similarity) },
  ];
  return (
    <section className="dw-kpi-grid" aria-busy={loading && !hasKpi}>
      <div className="dw-section-stamp dw-worth-stamp">2 Worth</div>
      {cards.map((card) => (
        <div className="dw-kpi" key={card.label}>
          <div className="dw-kpi-label">{card.label}</div>
          <div className="dw-kpi-value">{card.value}</div>
        </div>
      ))}
    </section>
  );
}

function shelfContext(rows) {
  const included = rows.filter((r) => r.shelf_status === "included");
  const shelfRows = included.length ? included : rows;
  const topProduct = shelfRows[0] || null;
  const familyRevenue = new Map();
  for (const row of included) {
    const family = row.product_family || "mixed shelf";
    familyRevenue.set(family, (familyRevenue.get(family) || 0) + asNumber(row.revenue));
  }
  const topFamily = [...familyRevenue.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] || "mixed shelf";
  return { topProduct, topFamily };
}

function Takeaway({ kpi, rows, threshold, loading }) {
  const hasKpi = Object.keys(kpi || {}).length > 0;
  const isPending = loading && (!hasKpi || !rows.length);
  const selected = compact(kpi.selected_products);
  const revenue = money(kpi.revenue);
  const avgSimilarity = sim(kpi.avg_similarity);
  const { topProduct, topFamily } = shelfContext(rows);
  const edge = rows.filter((r) => r.shelf_status === "borderline");
  const edgeRevenue = edge.reduce((sum, row) => sum + asNumber(row.revenue), 0);
  const call = asNumber(kpi.margin_rate) >= 0.52
    ? `Lead with ${topFamily}.`
    : `Use ${topFamily} as the demand read before broadening.`;
  return (
    <section className="dw-takeaway" aria-live="polite">
      <div className="dw-takeaway-main">
        <strong>What matters:</strong>
        <span>
          {isPending
            ? "Calculating this search against the live product shelf."
            : `This search finds ${selected} products worth ${revenue}, with ${avgSimilarity} average likeness. ${call}`}
        </span>
      </div>
      <div className="dw-takeaway-meta" aria-label="Current shelf summary">
        <span><b>Top match:</b> {isPending ? "calculating" : topProduct ? shortProductLabel(topProduct.product_name) : "waiting for rows"}</span>
        <span><b>Family:</b> {isPending ? "calculating" : topFamily}</span>
        <span><b>At edge:</b> {isPending ? "calculating" : `${compact(edge.length)} may enter`}</span>
        <span><b>Edge value:</b> {isPending ? "calculating" : money(edgeRevenue)}</span>
        <span><b>Minimum likeness:</b> {Number(threshold).toFixed(2)}</span>
      </div>
    </section>
  );
}

function EmptyState({ title = "No rows yet", detail = "Try broadening shelf width or choosing a preset chip." }) {
  return (
    <div className="dw-empty">
      <div className="dw-empty-duck">🦆</div>
      <strong>{title}</strong>
      <span>{detail}</span>
    </div>
  );
}

function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max);
}

function domainWithPadding(extent, fallback) {
  const [minValue, maxValue] = extent;
  if (!Number.isFinite(minValue) || !Number.isFinite(maxValue)) return fallback;
  if (minValue === maxValue) return [minValue - 0.01, maxValue + 0.01];
  const padding = (maxValue - minValue) * 0.08;
  return [minValue - padding, maxValue + padding];
}

function shortProductLabel(productName) {
  return String(productName)
    .replace(" - Golden Beak", "")
    .replace(" - Little Waddle", "")
    .slice(0, 30);
}

function shortSearchLabel(searchText) {
  const text = String(searchText || "this search").trim();
  if (!text) return "this search";
  return text.length > 46 ? `${text.slice(0, 43)}...` : text;
}

function labelMetrics(text) {
  const width = Math.min(188, Math.max(72, String(text).length * 6.3));
  return { width, height: 18, radius: Math.sqrt((width / 2) ** 2 + 12 ** 2) };
}

function handleKeyboardSelect(event, callback) {
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    callback();
  }
}

function SemanticLake({ rows, selectedProductId, setSelectedProductId, searchText, loading }) {
  const [hoveredProductId, setHoveredProductId] = useState(null);
  const lakeCounts = useMemo(() => ({
    included: rows.filter((r) => r.shelf_status === "included").length,
    edge: rows.filter((r) => r.shelf_status === "borderline").length,
    nearMiss: rows.filter((r) => r.shelf_status === "nearby").length,
  }), [rows]);
  const points = useMemo(() => {
    const usable = rows.filter((r) => r.x_semantic !== null && r.y_semantic !== null);
    if (!usable.length) return [];
    const xs = usable.map((r) => asNumber(r.x_semantic));
    const ys = usable.map((r) => asNumber(r.y_semantic));
    const revenues = usable.map((r) => asNumber(r.revenue));
    const xScale = d3.scaleLinear().domain(domainWithPadding(d3.extent(xs), [-0.01, 0.01])).range([58, 542]);
    const yScale = d3.scaleLinear().domain(domainWithPadding(d3.extent(ys), [-0.01, 0.01])).range([322, 42]);
    const radiusScale = d3.scaleSqrt().domain([0, Math.max(...revenues, 1)]).range([2.5, 10]).clamp(true);
    const included = usable.filter((r) => r.shelf_status === "included").slice(0, 72);
    const borderline = usable.filter((r) => r.shelf_status === "borderline").slice(0, 30);
    const nearby = usable.filter((r) => r.shelf_status === "nearby").slice(0, 18);
    return [...included, ...borderline, ...nearby].map((r) => ({
      ...r,
      cx: xScale(asNumber(r.x_semantic)),
      cy: yScale(asNumber(r.y_semantic)),
      radius: radiusScale(asNumber(r.revenue)),
    }));
  }, [rows]);

  const labelLayout = useMemo(() => {
    const topMatches = points
      .filter((p) => p.shelf_status === "included")
      .slice()
      .sort((a, b) => asNumber(b.similarity) - asNumber(a.similarity))
      .slice(0, 3);
    const labelNodes = topMatches.map((product, index) => {
      const side = product.cx < 300 ? 1 : -1;
      const label = shortProductLabel(product.product_name);
      const metrics = labelMetrics(label);
      const minX = metrics.width / 2 + 20;
      const maxX = 580 - metrics.width / 2;
      return {
        kind: "label",
        product,
        label,
        ...metrics,
        labelAnchor: side > 0 ? "start" : "end",
        targetX: clamp(product.cx + side * (64 + index * 12), minX, maxX),
        targetY: clamp(product.cy + [-64, 64, 116][index], 72, 302),
        x: clamp(product.cx + side * (64 + index * 12), minX, maxX),
        y: clamp(product.cy + [-64, 64, 116][index], 72, 302),
      };
    });
    const topMatch = topMatches[0];
    const duckNode = topMatch
      ? {
          kind: "duck",
          targetX: clamp(topMatch.cx + (topMatch.cx < 300 ? -30 : 30), 42, 558),
          targetY: clamp(topMatch.cy - topMatch.radius - 30, 36, 330),
          x: clamp(topMatch.cx + (topMatch.cx < 300 ? -30 : 30), 42, 558),
          y: clamp(topMatch.cy - topMatch.radius - 30, 36, 330),
        }
      : null;
    const nodes = duckNode ? [...labelNodes, duckNode] : [...labelNodes];
    if (nodes.length) {
      const simulation = d3.forceSimulation(nodes)
        .force("x", d3.forceX((d) => d.targetX).strength(0.82))
        .force("y", d3.forceY((d) => d.targetY).strength(0.82))
        .force("collide", d3.forceCollide((d) => (d.kind === "duck" ? 30 : d.radius + 13)).strength(1))
        .stop();
      for (let i = 0; i < 96; i += 1) simulation.tick();
    }
    const labels = nodes.filter((node) => node.kind === "label").map((node) => {
      const minX = node.width / 2 + 20;
      const maxX = 580 - node.width / 2;
      const labelCenterX = clamp(node.x, minX, maxX);
      const labelY = clamp(node.y, 72, 302);
      const labelX = node.labelAnchor === "start" ? labelCenterX - node.width / 2 : labelCenterX + node.width / 2;
      const dx = labelX - node.product.cx;
      const dy = labelY - node.product.cy;
      const distance = Math.sqrt(dx * dx + dy * dy) || 1;
      const startOffset = node.product.radius + 4;
      const lineEndX = node.labelAnchor === "start" ? labelX - 7 : labelX + 7;
      return {
        ...node.product,
        label: node.label,
        labelX,
        labelY,
        labelAnchor: node.labelAnchor,
        lineStartX: node.product.cx + (dx / distance) * startOffset,
        lineStartY: node.product.cy + (dy / distance) * startOffset,
        lineEndX,
        lineEndY: labelY - 4,
      };
    });
    const duck = nodes.find((node) => node.kind === "duck");
    return {
      labels,
      duck: duck ? { x: clamp(duck.x, 36, 564), y: clamp(duck.y, 34, 334) } : null,
    };
  }, [points]);
  const selectedPoint = points.find((p) => selectedProductId === p.product_id)
    || points.find((p) => p.shelf_status === "included");
  const selectedPointLabel = selectedPoint && selectedProductId === selectedPoint.product_id ? "Selected product" : "Top match";
  const explicitSelectedPoint = selectedProductId ? selectedPoint : null;
  const hoveredPoint = points.find((p) => p.product_id === hoveredProductId) || null;
  const tooltipPoint = hoveredPoint || explicitSelectedPoint;
  const tooltipLabel = hoveredPoint
    ? "Product peek"
    : selectedPointLabel;
  const tooltipBox = tooltipPoint ? (() => {
    const width = 198;
    const height = 64;
    const placeRight = tooltipPoint.cx < 320;
    const x = clamp(tooltipPoint.cx + (placeRight ? 18 : -width - 18), 18, 600 - width - 18);
    const y = clamp(
      tooltipPoint.cy < 150 ? tooltipPoint.cy + tooltipPoint.radius + 18 : tooltipPoint.cy - height / 2,
      18,
      370 - height - 18
    );
    return {
      x,
      y,
      width,
      height,
      pointerX: placeRight ? x : x + width,
      pointerY: y + height / 2,
      detailX: x + 12,
      detailY: y + 56,
    };
  })() : null;
  const keyboardProductIds = useMemo(() => new Set([
    ...labelLayout.labels.map((p) => p.product_id),
    selectedPoint?.product_id,
  ].filter(Boolean)), [labelLayout.labels, selectedPoint]);

  return (
    <section className="dw-lake-panel" aria-busy={loading}>
      <DuckFigure kind="sparkle" className="duck-lake-corner" />
      <div className="dw-lake-copy">
        <div className="dw-lake-kicker">3 Semantic Lake</div>
        <div className="dw-lake-legend">
          <span><i className="legend included" /> in shelf: clears cutoff</span>
          <span><i className="legend borderline" /> edge: almost fits</span>
          <span><i className="legend nearby" /> near miss: context</span>
        </div>
        <div className="dw-lake-stats" aria-label="Semantic Lake shelf counts" aria-live="polite">
          <span><b>{compact(lakeCounts.included)}</b> in shelf</span>
          <span><b>{compact(lakeCounts.edge)}</b> at edge</span>
          <span><b>{compact(lakeCounts.nearMiss)}</b> nearby</span>
        </div>
      </div>
      {!points.length ? <EmptyState title="No Semantic Lake yet" /> : (
      <svg className="dw-lake-map" viewBox="0 0 600 370" role="group" aria-label="Semantic Lake product map with selectable product points">
        <desc>Products are positioned from persisted semantic coordinates. Use the product shelf below for the full table view.</desc>
        <rect x="1" y="1" width="598" height="368" rx="8" className="pond-bg" />
        <path d="M26,74 C92,22 162,34 228,48 C316,68 382,22 476,44 C540,58 584,104 574,164 C564,226 594,282 530,326 C462,372 388,336 312,334 C218,332 162,362 88,318 C20,278 22,214 38,168 C50,132 -14,108 26,74Z" className="pond-shoreline" />
        <path d="M82,92 C134,78 176,84 224,110" className="pond-glint" />
        <path d="M392,278 C440,292 494,286 542,260" className="pond-glint" />
        {points.map((p) => {
          const selected = selectedProductId === p.product_id;
          const status = p.shelf_status || "nearby";
          const keyboardFocusable = selected || keyboardProductIds.has(p.product_id);
          return (
            <g
              key={p.product_id}
              role={keyboardFocusable ? "button" : undefined}
              tabIndex={keyboardFocusable ? "0" : "-1"}
              aria-label={keyboardFocusable ? `${p.product_name}, ${statusText(status)}, fit ${sim(p.similarity)}, revenue ${money(p.revenue)}` : undefined}
              onClick={() => setSelectedProductId(p.product_id)}
              onMouseEnter={() => setHoveredProductId(p.product_id)}
              onMouseLeave={() => setHoveredProductId(null)}
              onFocus={() => setHoveredProductId(p.product_id)}
              onBlur={() => setHoveredProductId(null)}
              onKeyDown={(event) => handleKeyboardSelect(event, () => setSelectedProductId(p.product_id))}
              className="map-point-group"
            >
              {selected && <circle cx={p.cx} cy={p.cy} r={p.radius + 5} className="point-halo" />}
              <circle
                cx={p.cx}
                cy={p.cy}
                r={selected ? p.radius + 2.5 : p.radius}
                className={`map-point ${status} ${selected ? "selected" : ""}`}
              />
            </g>
          );
        })}
        {labelLayout.duck && (
          <text x={labelLayout.duck.x} y={labelLayout.duck.y} className="lake-top-duck" textAnchor="middle">🦆</text>
        )}
        {labelLayout.labels.map((p) => (
          <g key={`label-${p.product_id}`}>
            <path d={`M${p.lineStartX},${p.lineStartY} L${p.lineEndX},${p.lineEndY}`} className="lake-label-line" />
            <text x={p.labelX} y={p.labelY} className="lake-label" textAnchor={p.labelAnchor}>
              {p.label}
            </text>
          </g>
        ))}
        <g className="lake-size-legend" aria-label="Circle size shows revenue">
          <text x="410" y="52" className="lake-size-title">circle size = revenue</text>
          <circle cx="422" cy="72" r="3" className="lake-size-dot" />
          <circle cx="446" cy="72" r="6" className="lake-size-dot" />
          <circle cx="476" cy="72" r="9" className="lake-size-dot" />
          <text x="452" y="96" className="lake-size-note" textAnchor="middle">higher revenue</text>
        </g>
        {tooltipPoint && tooltipBox && (
          <g className="lake-tooltip" aria-label={`${tooltipLabel} ${tooltipPoint.product_name}`}>
            <path
              d={`M${tooltipPoint.cx},${tooltipPoint.cy} L${tooltipBox.pointerX},${tooltipBox.pointerY}`}
              className="lake-tooltip-leader"
            />
            <rect x={tooltipBox.x} y={tooltipBox.y} width={tooltipBox.width} height={tooltipBox.height} rx="2" />
            <text x={tooltipBox.x + 12} y={tooltipBox.y + 18} className="lake-tooltip-kicker">{tooltipLabel}</text>
            <text x={tooltipBox.x + 12} y={tooltipBox.y + 36} className="lake-tooltip-title">{shortProductLabel(tooltipPoint.product_name)}</text>
            <text x={tooltipBox.detailX} y={tooltipBox.detailY} className="lake-tooltip-meta">
              <tspan>{statusText(tooltipPoint.shelf_status)}</tspan>
              <tspan dx="8">{sim(tooltipPoint.similarity)} fit</tspan>
              <tspan dx="8">{money(tooltipPoint.revenue)}</tspan>
            </text>
          </g>
        )}
      </svg>
      )}
    </section>
  );
}

function SalesTrend({ rows, selectedRows, selectedProduct }) {
  const points = useMemo(() => {
    const data = rows.map((r) => ({ month: r.month, revenue: asNumber(r.revenue), margin: asNumber(r.margin) }));
    const selectedData = selectedRows.map((r) => ({ month: r.month, revenue: asNumber(r.revenue), margin: asNumber(r.margin) }));
    const revMax = Math.max(...data.map((d) => d.revenue), ...selectedData.map((d) => d.revenue), 1);
    const xScale = d3.scaleLinear().domain([0, Math.max(data.length - 1, 1)]).range([48, 552]);
    const yScale = d3.scaleLinear().domain([0, revMax]).range([310, 42]);
    const byMonthIndex = new Map(data.map((d, i) => [String(d.month).slice(0, 10), i]));
    return {
      shelf: data.map((d, i) => ({
        ...d,
        x: xScale(i),
        y: yScale(d.revenue),
      })),
      selected: selectedData
        .filter((d) => byMonthIndex.has(String(d.month).slice(0, 10)))
        .map((d) => {
          const i = byMonthIndex.get(String(d.month).slice(0, 10));
          return {
            ...d,
            x: xScale(i),
            y: yScale(d.revenue),
          };
        }),
      yTicks: [0, revMax / 3, (revMax * 2) / 3, revMax].map((value) => ({ value, y: yScale(value) })),
      peak: data.slice().sort((a, b) => b.revenue - a.revenue)[0] || null,
    };
  }, [rows, selectedRows]);

  if (!points.shelf.length) return <section className="dw-panel"><EmptyState title="No trend rows" /></section>;
  const path = points.shelf.map((p, i) => `${i === 0 ? "M" : "L"}${p.x},${p.y}`).join(" ");
  const selectedPath = points.selected.map((p, i) => `${i === 0 ? "M" : "L"}${p.x},${p.y}`).join(" ");
  const area = `${path} L552,310 L48,310 Z`;

  return (
    <section className="dw-panel">
      <div className="dw-panel-head">
        <div>
          <h2>Sales trend</h2>
          <p>Monthly revenue for the shelf; select a lake point or row to overlay that product.</p>
        </div>
      </div>
      <div className="dw-chart-callout">
        {points.peak ? `Peak shelf month: ${monthLabel(points.peak.month)} at ${money(points.peak.revenue)}.` : "Monthly shelf revenue updates with the current search."}
      </div>
      <svg className="dw-chart" viewBox="0 0 600 350" role="img" aria-label="Monthly revenue trend for the current semantic shelf">
        <desc>Line chart of monthly revenue for products currently included by the selected search and shelf width.</desc>
        <rect x="1" y="1" width="598" height="348" rx="8" className="chart-bg" />
        {points.yTicks.map((tick) => (
          <g key={tick.value}>
            <line x1="58" x2="552" y1={tick.y} y2={tick.y} className="grid" />
            <text x="50" y={tick.y + 4} className="axis-label" textAnchor="end">{money(tick.value)}</text>
          </g>
        ))}
        <line x1="48" x2="48" y1="42" y2="310" className="axis" />
        <path d={area} className="area" />
        <path d={path} className="line" />
        {selectedPath && <path d={selectedPath} className="line secondary" />}
        {points.shelf.map((p, i) => (
          <g key={`${p.month}-${i}`}>
            <circle cx={p.x} cy={p.y} r="4" className="line-dot" />
            <title>{`${monthLabel(p.month)}: ${money(p.revenue)}`}</title>
          </g>
        ))}
        {points.selected.map((p, i) => (
          <g key={`selected-${p.month}-${i}`}>
            <circle cx={p.x} cy={p.y} r="3.5" className="line-dot selected-product-dot" />
            <title>{`${selectedProduct?.product_name || "Selected product"} ${monthLabel(p.month)}: ${money(p.revenue)}`}</title>
          </g>
        ))}
        {points.shelf.filter((_, i) => i % Math.ceil(points.shelf.length / 6 || 1) === 0).map((p) => (
          <text key={p.month} x={p.x} y="332" className="tick" textAnchor="middle">{monthLabel(p.month)}</text>
        ))}
        <g className="trend-legend">
          <line x1="404" x2="438" y1="44" y2="44" className="line" />
          <text x="446" y="48">shelf</text>
          <line x1="404" x2="438" y1="64" y2="64" className="line secondary" />
          <text x="446" y="68">{selectedProduct ? "selected product" : "select a product"}</text>
        </g>
      </svg>
    </section>
  );
}

function CategoryMix({ rows }) {
  const maxRevenue = Math.max(...rows.map((r) => asNumber(r.revenue)), 1);
  const summary = rows.slice(0, 5).map((r) => `${r.product_family}: ${money(r.revenue)} revenue`).join("; ");
  return (
    <section className="dw-panel">
      <div className="dw-panel-head">
        <div>
          <h2>Category mix</h2>
          <p>Revenue by product family.</p>
        </div>
      </div>
      {!rows.length ? <EmptyState title="No category mix" /> : (
        <div className="dw-bars" role="list" aria-label={`Revenue by product family for the current semantic shelf. ${summary}`}>
          {rows.slice(0, 10).map((r) => (
            <div className="dw-bar-row" key={r.product_family} role="listitem">
              <div className="dw-bar-label">
                <strong>{r.product_family}</strong>
                <span>{compact(r.products)} products · {pct(r.margin_rate)} margin</span>
              </div>
              <div className="dw-bar-track">
                <div className="dw-bar-fill" style={{ width: `${Math.max(3, (asNumber(r.revenue) / maxRevenue) * 100)}%` }} />
              </div>
              <div className="dw-bar-value">{money(r.revenue)}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

function MerchandisingCall({ kpi, rows, mixRows, selectedProduct, searchText, threshold, loading }) {
  const hasKpi = Object.keys(kpi || {}).length > 0;
  const isPending = loading && (!hasKpi || !rows.length);
  const included = rows.filter((r) => r.shelf_status === "included");
  const edge = rows.filter((r) => r.shelf_status === "borderline");
  const edgeRevenue = edge.reduce((sum, row) => sum + asNumber(row.revenue), 0);
  const topFamily = mixRows[0]?.product_family || shelfContext(rows).topFamily;
  const marginRate = asNumber(kpi.margin_rate);
  const avgSimilarity = asNumber(kpi.avg_similarity);
  const searchLabel = shortSearchLabel(searchText);
  const worth = `${money(kpi.revenue)} across ${compact(kpi.selected_products)} products`;
  const signal = `${pct(marginRate)} margin and ${sim(avgSimilarity)} average fit`;
  const action = marginRate >= 0.52
    ? `For "${searchLabel}", lead with ${topFamily}: ${worth}, ${signal}, and only ${compact(edge.length)} edge fits to review.`
    : `For "${searchLabel}", use ${topFamily} as demand evidence: ${worth}, ${signal}, with ${money(edgeRevenue)} waiting at the edge.`;
  const focus = selectedProduct
    ? `${shortProductLabel(selectedProduct.product_name)} is selected: ${money(selectedProduct.revenue)} revenue, ${money(selectedProduct.margin)} margin, ${compact(selectedProduct.units)} units, ${sim(selectedProduct.similarity)} fit.`
    : "Click a lake point or shelf row to test one product against the shelf trend before changing shelf width.";
  return (
    <section className="dw-decision" aria-live="polite">
      <div>
        <div className="dw-section-stamp">Decision</div>
        <h2>Merchandising call</h2>
        <p>{isPending ? "Waiting for shelf rows before making the call." : action}</p>
      </div>
      <div className="dw-decision-grid">
        <span><b>Lead with</b>{isPending ? "calculating" : topFamily}</span>
        <span><b>Worth</b>{isPending ? "calculating" : worth}</span>
        <span><b>Signal</b>{isPending ? "calculating" : signal}</span>
        <span><b>Next review</b>{isPending ? "calculating" : `${compact(edge.length)} edge fits worth ${money(edgeRevenue)}`}</span>
      </div>
      <div className="dw-decision-note">{isPending ? "The decision updates after MotherDuck returns the current semantic shelf." : focus}</div>
    </section>
  );
}

function ProductShelfTable({ rows, selectedProductId, setSelectedProductId, loading }) {
  if (!rows.length) return <section className="dw-panel"><EmptyState title="No product shelf" /></section>;
  const included = rows.filter((r) => r.shelf_status === "included");
  const borderline = rows.filter((r) => r.shelf_status === "borderline");
  const tableRows = [...included.slice(0, 18), ...borderline.slice(0, 8)];
  const topRevenueProduct = included.slice().sort((a, b) => asNumber(b.revenue) - asNumber(a.revenue))[0] || tableRows[0];
  return (
    <section className="dw-panel dw-table-panel" aria-busy={loading}>
      <div className="dw-panel-head">
        <div>
          <div className="dw-section-stamp">4 Shelf</div>
          <h2>Product shelf</h2>
          <p>Included rows drive worth; edge rows show what the shelf-width slider may invite in or push out.</p>
        </div>
      </div>
      <div className="dw-shelf-summary" aria-label="Product shelf summary" aria-live="polite">
        <span><b>In shelf</b>{compact(included.length)} products</span>
        <span><b>At edge</b>{compact(borderline.length)} near misses</span>
        <span><b>Revenue anchor</b>{topRevenueProduct ? shortProductLabel(topRevenueProduct.product_name) : "waiting for rows"}</span>
        <span><b>Row action</b>{loading ? "Updating rows" : "Select to sync the lake note"}</span>
      </div>
      <div className="dw-table-wrap">
        <table className="dw-table">
          <thead>
            <tr>
              <th>Product</th>
              <th>Family</th>
              <th>Status</th>
              <th>Fit</th>
              <th>Revenue</th>
              <th>Margin</th>
              <th>Units</th>
            </tr>
          </thead>
          <tbody>
            {tableRows.map((r) => (
              <tr
                key={r.product_id}
                className={selectedProductId === r.product_id ? "selected-row" : ""}
              >
                <td data-label="Product">
                  <button
                    type="button"
                    className="dw-row-select"
                    aria-pressed={selectedProductId === r.product_id}
                    onClick={() => setSelectedProductId(r.product_id)}
                  >
                    <strong>{r.product_name}</strong><span>{r.brand}</span>
                  </button>
                </td>
                <td data-label="Family">{r.product_family}</td>
                <td data-label="Status"><span className={`status ${r.shelf_status}`}>{statusText(r.shelf_status)}</span></td>
                <td data-label="Fit">{sim(r.similarity)}</td>
                <td data-label="Revenue">{money(r.revenue)}</td>
                <td data-label="Margin">{money(r.margin)}</td>
                <td data-label="Units">{compact(r.units)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function TechnicalNotes() {
  return (
    <section className="dw-tech">
      <div>
        <div className="dw-detail-kicker">How DuckWorth Works</div>
        <h2>Recommendation engine powered by semantic search.</h2>
      </div>
      <div className="dw-tech-grid">
        <div>
          <strong>1. Turn text into meaning</strong>
          <span>MotherDuck `embedding()` turns product copy and searches into vectors, so “bath time gift” can find towels, toys, and nursery items.</span>
        </div>
        <div>
          <strong>2. Find what the shopper meant</strong>
          <span>`array_cosine_similarity()` ranks products by meaning, even when the search skips exact product words or spelling.</span>
        </div>
        <div>
          <strong>3. Spread Semantic Lake</strong>
          <span>Python L2-normalizes product vectors, runs UMAP with cosine distance and spread-out settings, then persists the 2D coordinates that draw Semantic Lake.</span>
        </div>
        <div>
          <strong>4. Join to sales marts</strong>
          <span>MotherDuck SQL rolls the shelf into revenue, margin, trend, mix, and product detail views.</span>
        </div>
      </div>
    </section>
  );
}

export default function Dive() {
  const [selectedPresetId, setSelectedPresetId] = useDiveState("preset", "baby_bath");
  const [searchText, setSearchText] = useDiveState("search", PRESETS[0].query);
  const [threshold, setThreshold] = useDiveState("threshold", PRESETS[0].threshold);
  const [thresholdPresetId, setThresholdPresetId] = useDiveState("thresholdPreset", "preset_default");
  const [selectedProductId, setSelectedProductId] = useDiveState("product", null);
  const activePreset = PRESETS.find((p) => p.id === selectedPresetId) || PRESETS[0];
  const effectiveSearchText = activePreset.query;
  const savedThreshold = Number(threshold);
  const thresholdIsForActivePreset = thresholdPresetId === activePreset.id;
  const effectiveThreshold = thresholdIsForActivePreset && Number.isFinite(savedThreshold)
    ? clamp(savedThreshold, 0, 1)
    : activePreset.threshold;

  const queryArgs = useMemo(() => {
    const presetArg = sqlString(activePreset.id);
    const searchArg = sqlString(effectiveSearchText);
    const thresholdArg = Number(effectiveThreshold).toFixed(2);
    const startArg = `DATE ''${START_MONTH}''`;
    const endArg = `DATE ''${END_MONTH}''`;
    const regionArg = sqlString("all");
    const channelArg = sqlString("all");
    return { presetArg, searchArg, thresholdArg, startArg, endArg, regionArg, channelArg };
  }, [activePreset.id, effectiveSearchText, effectiveThreshold]);

  const args = [
    queryArgs.presetArg,
    queryArgs.searchArg,
    queryArgs.thresholdArg,
    queryArgs.startArg,
    queryArgs.endArg,
    queryArgs.regionArg,
    queryArgs.channelArg,
  ].join(", ");

  const productSql = `SELECT * FROM "duckworth"."main".semantic_product_search(${args});`;
  const kpiSql = `SELECT * FROM "duckworth"."main".semantic_shelf_kpis(${args});`;
  const trendSql = `SELECT * FROM "duckworth"."main".semantic_shelf_trend(${args});`;
  const mixSql = `SELECT * FROM "duckworth"."main".semantic_family_mix(${args});`;

  const products = useRows(productSql);
  const kpis = useRows(kpiSql);
  const trend = useRows(trendSql);
  const mix = useRows(mixSql);

  const kpi = kpis.rows[0] || {};
  const selectedProduct = products.rows.find((row) => row.product_id === selectedProductId) || null;
  const selectedTrendSql = `
    SELECT
      month,
      SUM(units)::INTEGER AS units,
      SUM(revenue)::DOUBLE AS revenue,
      SUM(margin)::DOUBLE AS margin
    FROM "duckworth"."main".monthly_product_sales
    WHERE product_id = ${sqlString(selectedProduct?.product_id || "__none__")}
      AND month BETWEEN ${queryArgs.startArg} AND ${queryArgs.endArg}
    GROUP BY month
    ORDER BY month;
  `;

  const selectedTrend = useRows(selectedTrendSql);

  const hasError = products.error || kpis.error || trend.error || mix.error || selectedTrend.error;
  const isLoading = products.loading || kpis.loading || trend.loading || mix.loading || selectedTrend.loading;

  return (
    <Shell>
      <Hero />
      <StoryRail />
      <div className="dw-command-grid">
        <Controls
          selectedPresetId={selectedPresetId}
          setSelectedPresetId={setSelectedPresetId}
          searchText={effectiveSearchText}
          setSearchText={setSearchText}
          threshold={effectiveThreshold}
          setThreshold={setThreshold}
          setThresholdPresetId={setThresholdPresetId}
          setSelectedProductId={setSelectedProductId}
          loading={isLoading}
        />
        <div className="dw-worth-stack">
          <KPIBar kpi={kpi} loading={isLoading} />
          <Takeaway kpi={kpi} rows={products.rows} threshold={effectiveThreshold} loading={isLoading} />
        </div>
      </div>

      {hasError && (
        <section className="dw-error">
          <strong>Query hiccup.</strong>
          <span>
            Check that the DuckWorth SQL setup ran in the duckworth database. Demos, naturally, prefer tables to exist.
          </span>
        </section>
      )}

      <SemanticLake
        rows={products.rows}
        selectedProductId={selectedProductId}
        setSelectedProductId={setSelectedProductId}
        searchText={effectiveSearchText}
        loading={isLoading}
      />

      <ProductShelfTable rows={products.rows} selectedProductId={selectedProductId} setSelectedProductId={setSelectedProductId} loading={isLoading} />

      <div className="dw-grid-main">
        <SalesTrend rows={trend.rows} selectedRows={selectedTrend.rows} selectedProduct={selectedProduct} />
        <CategoryMix rows={mix.rows} />
      </div>

      <MerchandisingCall
        kpi={kpi}
        rows={products.rows}
        mixRows={mix.rows}
        selectedProduct={selectedProduct}
        searchText={effectiveSearchText}
        threshold={effectiveThreshold}
        loading={isLoading}
      />

      <TechnicalNotes />

      <footer className="dw-footer">
        <span>DuckWorth runs semantic product search in MotherDuck SQL, then rolls up live sales marts in a Dive.</span>
        <span>Tiny duck, actual utility.</span>
      </footer>
    </Shell>
  );
}

const CSS = `
:root {
  --md-cream-paper: #f4efea;
  --md-frost-white: #ffffff;
  --md-chalk-gray: #f8f8f7;
  --md-ice-wash: #ebf9ff;
  --md-charcoal-ink: #383838;
  --md-pencil-gray: #a1a1a1;
  --md-graphite: #696969;
  --md-sky-crayon: #6fc2ff;
  --md-canary-banner: #ffde00;
  --md-duck-bill-orange: #ff9538;
  --md-mint-sketch: #38c1b0;
  --md-lilac-sketch: #b291de;
  --md-periwinkle-sketch: #7597ee;
  --radius-sm: 2px;
  --border-ink: 2px solid var(--md-charcoal-ink);
  --shadow-hard: -6px 6px 0 0 var(--md-charcoal-ink);
  --font-brand-mono: "IBM Plex Mono", "JetBrains Mono", "Space Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --font-ui: "Inter", ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.dw-shell {
  position: relative;
  min-height: 100vh;
  max-width: 1240px;
  margin: 0 auto;
  padding: 18px;
  color: var(--md-charcoal-ink);
  background: var(--md-cream-paper);
  font-family: var(--font-brand-mono);
  letter-spacing: 0;
}
.dw-shell, .dw-shell *, .dw-shell *::before, .dw-shell *::after { box-sizing: border-box; }
.dw-duck-decor {
  pointer-events: none;
  position: fixed;
  inset: 0;
  z-index: 0;
  overflow: hidden;
}
.dw-duck-figure {
  pointer-events: none;
  user-select: none;
  display: block;
  object-fit: contain;
  filter: drop-shadow(-4px 4px 0 var(--md-charcoal-ink));
}
.dw-duck-decor .dw-duck-figure {
  position: absolute;
  opacity: .72;
}
.duck-captain { width: 108px; top: 96px; right: 2px; transform: rotate(10deg); }
.duck-sparkle { width: 88px; top: 52vh; left: 8px; transform: rotate(-12deg); }
.duck-float { width: 118px; right: 8px; bottom: 16vh; transform: rotate(-8deg); }
.duck-sleepy { width: 98px; left: 18px; bottom: 20px; transform: rotate(7deg); opacity: .58; }
.dw-shell > :not(style):not(.dw-duck-decor) {
  position: relative;
  z-index: 1;
}
.dw-hero {
  position: relative;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  padding: 22px;
  border: var(--border-ink);
  border-radius: var(--radius-sm);
  background: var(--md-frost-white);
  color: var(--md-charcoal-ink);
  box-shadow: var(--shadow-hard);
  overflow: hidden;
}
.duck-hero { width: 108px; min-width: 88px; margin: -8px 0 -14px; transform: rotate(-6deg); }
.dw-eyebrow {
  display: inline-block;
  padding: 4px 8px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-canary-banner);
  text-transform: uppercase;
  letter-spacing: 0;
  font-size: 12px;
  color: var(--md-charcoal-ink);
  font-weight: 700;
}
.dw-hero h1 { margin: 10px 0 0; font-size: 48px; line-height: 0.96; letter-spacing: 0; font-weight: 400; text-transform: none; }
.dw-tagline { display: grid; gap: 4px; margin: 10px 0 0; font-size: 18px; color: var(--md-charcoal-ink); font-weight: 500; line-height: 1.25; }
.dw-tagline span { display: block; font-weight: 700; }
.dw-story-rail {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin: 0 0 14px;
}
.dw-story-step {
  display: grid;
  grid-template-columns: auto 1fr;
  grid-template-rows: auto auto;
  column-gap: 8px;
  align-items: center;
  min-height: 58px;
  padding: 9px 10px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-frost-white);
}
.dw-story-step span {
  grid-row: span 2;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border: 1.5px solid var(--md-charcoal-ink);
  background: var(--md-canary-banner);
  font-size: 12px;
  font-weight: 800;
}
.dw-story-step strong { font-size: 12px; text-transform: uppercase; }
.dw-story-step em { color: var(--md-graphite); font-size: 11px; font-style: normal; font-weight: 600; }
.dw-panel {
  background: var(--md-frost-white);
  border: var(--border-ink);
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-hard);
}
.dw-command-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 14px;
  align-items: start;
  margin-bottom: 14px;
}
.dw-worth-stack {
  display: grid;
  gap: 10px;
}
.dw-kpi {
  background: var(--md-frost-white);
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  box-shadow: none;
}
.dw-controls { padding: 14px; margin-bottom: 0; background: var(--md-chalk-gray); }
.dw-judge-cue {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  align-items: center;
  margin: 0 0 12px;
  padding: 8px 10px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-canary-banner);
  color: var(--md-charcoal-ink);
  font-size: 12px;
  font-weight: 700;
}
.dw-judge-cue span { font-weight: 600; }
.dw-control-top { display: grid; grid-template-columns: minmax(280px, 1.6fr) minmax(260px, 0.9fr); gap: 20px; }
.dw-label { display: flex; flex-direction: column; gap: 9px; font-weight: 700; color: var(--md-charcoal-ink); text-transform: uppercase; font-size: 12px; }
.dw-search-form { margin: 0; }
.dw-search-shell { position: relative; }
.dw-search, select {
  width: 100%;
  border: var(--border-ink);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
  font-family: var(--font-brand-mono);
  font-size: 14px;
  background: var(--md-frost-white);
  color: var(--md-charcoal-ink);
  outline: none;
}
.dw-search:focus, select:focus { background: var(--md-ice-wash); box-shadow: -3px 3px 0 0 var(--md-sky-crayon); }
.dw-search.public-mode {
  padding-right: 50px;
  background: #e8e6e1;
  color: var(--md-graphite);
  cursor: default;
}
.dw-search.public-mode:focus { background: #e8e6e1; box-shadow: none; }
.dw-dice-button {
  position: absolute;
  right: 7px;
  top: 50%;
  transform: translateY(-50%);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border: var(--border-ink);
  border-radius: var(--radius-sm);
  background: var(--md-canary-banner);
  color: var(--md-charcoal-ink);
  font-family: var(--font-brand-mono);
  font-size: 19px;
  font-weight: 800;
  cursor: pointer;
  box-shadow: -3px 3px 0 0 var(--md-charcoal-ink);
}
.dw-dice-button:hover { background: var(--md-sky-crayon); }
.dw-dice-face {
  display: grid;
  grid-template-columns: repeat(3, 4px);
  grid-template-rows: repeat(3, 4px);
  gap: 3px;
  padding: 2px;
}
.dw-dice-face span {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--md-charcoal-ink);
}
.dw-dice-face span:nth-child(1) { grid-area: 1 / 1; }
.dw-dice-face span:nth-child(2) { grid-area: 1 / 3; }
.dw-dice-face span:nth-child(3) { grid-area: 2 / 2; }
.dw-dice-face span:nth-child(4) { grid-area: 3 / 1; }
.dw-dice-face span:nth-child(5) { grid-area: 3 / 3; }
.dw-search-note { display: block; padding: 8px 9px; border: 1.5px solid var(--md-charcoal-ink); border-radius: var(--radius-sm); background: var(--md-ice-wash); color: var(--md-charcoal-ink); font-size: 12px; font-weight: 600; line-height: 1.35; text-transform: none; }
.dw-search-note code { font-size: 11px; }
.dw-threshold input { accent-color: var(--md-duck-bill-orange); width: 100%; }
.dw-threshold-copy { display: flex; justify-content: space-between; font-size: 12px; color: var(--md-graphite); font-weight: 600; text-transform: none; }
.dw-chip-row { display: flex; flex-wrap: nowrap; gap: 6px; margin: 0 0 12px; overflow-x: auto; padding: 0 2px 4px 0; }
.dw-pill { min-height: 32px; border: var(--border-ink); background: var(--md-frost-white); border-radius: var(--radius-sm); padding: 5px 8px; font-family: var(--font-brand-mono); font-size: 12px; line-height: 1; white-space: nowrap; font-weight: 700; color: var(--md-charcoal-ink); cursor: pointer; transition: transform .16s ease, background .16s ease, box-shadow .16s ease; }
.dw-pill:hover { transform: translate(2px, -2px); box-shadow: -3px 3px 0 0 var(--md-charcoal-ink); }
.dw-pill.active { background: var(--md-sky-crayon); color: var(--md-charcoal-ink); box-shadow: -3px 3px 0 0 var(--md-charcoal-ink); }
.dw-pill-reset { min-height: 24px; align-self: center; padding: 3px 6px; font-size: 10px; background: var(--md-canary-banner); }
.dw-pill:focus-visible, .dw-dice-button:focus-visible, .dw-threshold input:focus-visible {
  outline: 3px solid var(--md-duck-bill-orange);
  outline-offset: 2px;
}
.dw-kpi-grid { display: grid; grid-template-columns: repeat(2, minmax(130px, 1fr)); gap: 10px; margin: 0; }
.dw-section-stamp {
  width: fit-content;
  padding: 3px 7px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-canary-banner);
  color: var(--md-charcoal-ink);
  font-size: 10px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0;
}
.dw-worth-stamp { grid-column: 1 / -1; }
.dw-kpi { padding: 10px 11px; min-height: 66px; }
.dw-kpi-label { color: var(--md-graphite); font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0; }
.dw-kpi-value { margin-top: 8px; font-size: 26px; line-height: 1; font-weight: 700; letter-spacing: 0; color: var(--md-charcoal-ink); }
.dw-takeaway {
  display: grid;
  grid-template-columns: minmax(240px, 1fr);
  gap: 7px;
  align-items: center;
  margin: 0;
  padding: 9px 10px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-canary-banner);
  color: var(--md-charcoal-ink);
  font-size: 12px;
  font-weight: 700;
}
.dw-takeaway-main { display: flex; flex-wrap: wrap; gap: 5px 7px; align-items: center; }
.dw-takeaway-main span { font-weight: 600; }
.dw-takeaway-meta { display: flex; flex-wrap: wrap; gap: 4px 10px; margin-left: 0; color: var(--md-charcoal-ink); font-size: 10px; line-height: 1.2; }
.dw-takeaway-meta span { min-width: 0; overflow-wrap: anywhere; }
.dw-takeaway-meta b { color: var(--md-graphite); text-transform: uppercase; }
.dw-grid-main, .dw-grid-side { display: grid; grid-template-columns: 1fr; gap: 16px; margin-bottom: 16px; }
.dw-panel { padding: 16px; overflow: hidden; }
.dw-panel-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 14px; margin-bottom: 12px; }
.dw-panel h2 { margin: 0; font-size: 21px; letter-spacing: 0; font-weight: 600; text-transform: uppercase; }
.dw-panel p { margin: 5px 0 0; color: var(--md-graphite); line-height: 1.4; font-size: 14px; }
.dw-chart-callout { width: fit-content; margin: -2px 0 8px; padding: 6px 8px; border: 1.5px solid var(--md-charcoal-ink); border-radius: var(--radius-sm); background: var(--md-ice-wash); color: var(--md-charcoal-ink); font-size: 12px; font-weight: 800; }
.dw-lake-panel {
  position: relative;
  margin: 18px 0;
  padding: 16px;
  overflow: hidden;
  border: var(--border-ink);
  border-radius: var(--radius-sm);
  color: var(--md-charcoal-ink);
  background: var(--md-ice-wash);
  box-shadow: var(--shadow-hard);
}
.duck-lake-corner {
  position: absolute;
  z-index: 0;
  width: 72px;
  right: 8px;
  top: 64px;
  opacity: .38;
  transform: rotate(9deg);
}
.dw-lake-copy { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; margin-bottom: 8px; }
.dw-lake-kicker {
  width: fit-content;
  padding: 4px 8px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-canary-banner);
  color: var(--md-charcoal-ink);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0;
}
.dw-lake-legend { display: flex; flex-wrap: wrap; gap: 10px; color: var(--md-charcoal-ink); font-size: 12px; font-weight: 700; }
.dw-lake-stats { display: flex; flex-wrap: wrap; gap: 6px; color: var(--md-charcoal-ink); font-size: 11px; font-weight: 700; }
.dw-lake-stats span { display: inline-flex; align-items: baseline; gap: 4px; padding: 4px 7px; border: 1.5px solid var(--md-charcoal-ink); border-radius: var(--radius-sm); background: var(--md-frost-white); }
.dw-lake-stats b { color: var(--md-duck-bill-orange); font-size: 12px; }
.dw-lake-map { width: 100%; height: auto; display: block; min-height: 280px; }
.pond-bg { fill: var(--md-ice-wash); stroke: var(--md-charcoal-ink); stroke-width: 2; rx: 2; }
.pond-shoreline { fill: rgba(56, 193, 176, .18); stroke: var(--md-mint-sketch); stroke-width: 2; }
.pond-glint { fill: none; stroke: var(--md-sky-crayon); stroke-width: 2; stroke-linecap: round; }
.lake-label-line { fill: none; stroke: var(--md-charcoal-ink); stroke-width: 1.1; stroke-dasharray: 4 6; opacity: .58; }
.lake-label { fill: var(--md-charcoal-ink); font-size: 11px; font-weight: 700; paint-order: stroke; stroke: var(--md-ice-wash); stroke-width: 5px; }
.lake-top-duck { font-size: 24px; paint-order: stroke; stroke: var(--md-ice-wash); stroke-width: 6px; }
.lake-size-title, .lake-size-note { fill: var(--md-charcoal-ink); font-size: 10px; font-weight: 700; text-transform: uppercase; }
.lake-size-dot { fill: rgba(255,222,0,.5); stroke: var(--md-charcoal-ink); stroke-width: 1.5; }
.lake-tooltip { pointer-events: none; filter: drop-shadow(-3px 3px 0 var(--md-charcoal-ink)); }
.lake-tooltip rect { fill: var(--md-frost-white); stroke: var(--md-charcoal-ink); stroke-width: 1.5; }
.lake-tooltip-leader { fill: none; stroke: var(--md-charcoal-ink); stroke-width: 1.25; opacity: .62; }
.lake-tooltip-kicker { fill: var(--md-duck-bill-orange); font-size: 9px; font-weight: 800; text-transform: uppercase; }
.lake-tooltip-title { fill: var(--md-charcoal-ink); font-size: 11px; font-weight: 800; text-transform: uppercase; }
.lake-tooltip-meta { fill: var(--md-graphite); font-size: 10px; font-weight: 800; }
.dw-map, .dw-chart { width: 100%; height: auto; display: block; }
.map-bg, .chart-bg { fill: var(--md-frost-white); stroke: var(--md-charcoal-ink); stroke-width: 2; rx: 2; }
.axis, .grid { stroke: rgba(56,56,56,.18); stroke-width: 1; }
.axis-label, .tick { fill: var(--md-graphite); font-size: 11px; font-weight: 700; font-family: var(--font-ui); }
.map-point-group { cursor: pointer; }
.map-point-group:focus { outline: none; }
.map-point-group:focus-visible .map-point { stroke-width: 3; opacity: 1; }
.map-point { stroke: var(--md-charcoal-ink); stroke-width: 1.25; opacity: .68; transition: r .16s ease, opacity .16s ease; }
.map-point.included { fill: var(--md-canary-banner); opacity: .88; stroke-dasharray: none; }
.map-point.borderline { fill: var(--md-duck-bill-orange); opacity: .74; stroke-width: 1.7; stroke-dasharray: 4 2; }
.map-point.nearby { fill: var(--md-sky-crayon); opacity: .38; stroke-width: 1.3; stroke-dasharray: 1 3; }
.map-point.selected { stroke-width: 3; opacity: 1; stroke-dasharray: none; }
.point-halo { fill: rgba(255,222,0,.20); }
.dw-map-legend { display: flex; gap: 10px; flex-wrap: wrap; font-size: 12px; font-weight: 700; color: var(--md-charcoal-ink); }
.legend { display: inline-block; width: 11px; height: 11px; border-radius: 99px; margin-right: 5px; vertical-align: -1px; }
.legend.included { background: var(--md-canary-banner); border: 1px solid var(--md-charcoal-ink); }
.legend.borderline { background: var(--md-duck-bill-orange); border: 2px dashed var(--md-charcoal-ink); }
.legend.nearby { background: transparent; border: 2px dotted var(--md-charcoal-ink); box-shadow: inset 0 0 0 3px var(--md-sky-crayon); }
.area { fill: rgba(111,194,255,.22); }
.line { fill: none; stroke: var(--md-sky-crayon); stroke-width: 4; stroke-linecap: square; stroke-linejoin: round; }
.line.secondary { stroke: var(--md-duck-bill-orange); stroke-width: 3; stroke-dasharray: 7 6; }
.line-dot { fill: var(--md-sky-crayon); stroke: var(--md-charcoal-ink); stroke-width: 2; }
.selected-product-dot { fill: var(--md-duck-bill-orange); }
.trend-legend text { fill: var(--md-charcoal-ink); font-size: 11px; font-weight: 800; text-transform: uppercase; }
.dw-bars { display: flex; flex-direction: column; gap: 12px; }
.dw-bar-row { display: grid; grid-template-columns: 180px 1fr 86px; align-items: center; gap: 12px; }
.dw-bar-label strong { display: block; font-size: 13px; }
.dw-bar-label span { color: var(--md-graphite); font-size: 12px; font-weight: 500; }
.dw-bar-track { height: 14px; border-radius: var(--radius-sm); background: var(--md-ice-wash); border: 1.5px solid var(--md-charcoal-ink); overflow: hidden; }
.dw-bar-fill { height: 100%; border-radius: 0; background: var(--md-mint-sketch); }
.dw-bar-value { font-weight: 700; font-size: 13px; text-align: right; }
.dw-detail-kicker { text-transform: uppercase; letter-spacing: 0; color: var(--md-duck-bill-orange); font-size: 12px; font-weight: 700; }
.dw-decision {
  display: grid;
  gap: 12px;
  margin-bottom: 16px;
  padding: 16px;
  border: var(--border-ink);
  border-radius: var(--radius-sm);
  background: var(--md-frost-white);
  color: var(--md-charcoal-ink);
  box-shadow: var(--shadow-hard);
}
.dw-decision h2 { margin: 6px 0 0; font-size: 24px; line-height: 1.05; font-weight: 600; text-transform: uppercase; letter-spacing: 0; }
.dw-decision p { margin: 6px 0 0; max-width: 760px; font-size: 16px; line-height: 1.35; font-weight: 700; }
.dw-decision-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
}
.dw-decision-grid span {
  display: grid;
  gap: 3px;
  min-width: 0;
  padding: 9px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-canary-banner);
  font-size: 12px;
  font-weight: 800;
  overflow-wrap: anywhere;
}
.dw-decision-grid b { color: var(--md-graphite); font-size: 10px; text-transform: uppercase; }
.dw-decision-note {
  padding: 10px 12px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-ice-wash);
  font-size: 13px;
  font-weight: 700;
}
.dw-tech {
  display: grid;
  gap: 14px;
  margin-top: 18px;
  padding: 18px 20px 20px;
  border: var(--border-ink);
  border-radius: var(--radius-sm);
  background: var(--md-charcoal-ink);
  color: var(--md-frost-white);
  box-shadow: var(--shadow-hard);
}
.dw-tech h2 { margin: 4px 0 0; font-size: 22px; letter-spacing: 0; font-weight: 500; text-transform: uppercase; }
.dw-tech-grid { display: grid; grid-template-columns: 1fr; gap: 9px; }
.dw-tech-grid div { padding: 12px 13px; border-radius: var(--radius-sm); background: #4a4a4a; border: 1.5px solid var(--md-frost-white); }
.dw-tech-grid strong { display: block; margin-bottom: 7px; color: var(--md-canary-banner); font-size: 15px; line-height: 1.15; }
.dw-tech-grid span { color: var(--md-ice-wash); font-size: 12px; line-height: 1.42; font-weight: 500; }
.dw-table-panel { padding-bottom: 12px; }
.dw-shelf-summary {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin: 0 0 12px;
}
.dw-shelf-summary span {
  display: grid;
  gap: 3px;
  min-width: 0;
  padding: 8px 9px;
  border: 1.5px solid var(--md-charcoal-ink);
  border-radius: var(--radius-sm);
  background: var(--md-ice-wash);
  color: var(--md-charcoal-ink);
  font-size: 11px;
  font-weight: 700;
  overflow-wrap: anywhere;
}
.dw-shelf-summary b {
  color: var(--md-graphite);
  font-size: 10px;
  text-transform: uppercase;
}
.dw-table-wrap { overflow-x: auto; border-radius: var(--radius-sm); border: var(--border-ink); }
.dw-table { width: 100%; border-collapse: collapse; background: white; min-width: 860px; }
.dw-table th { text-align: left; color: var(--md-charcoal-ink); font-size: 12px; text-transform: uppercase; letter-spacing: 0; padding: 12px; background: var(--md-canary-banner); border-bottom: var(--border-ink); }
.dw-table td { padding: 12px; border-top: 1.5px solid var(--md-charcoal-ink); font-size: 14px; font-family: var(--font-ui); letter-spacing: 0; }
.dw-table tbody tr.selected-row { background: var(--md-ice-wash); }
.dw-table tbody tr:hover { background: var(--md-ice-wash); }
.dw-table td span { display: block; color: var(--md-graphite); font-size: 12px; margin-top: 3px; }
.dw-row-select {
  display: grid;
  gap: 3px;
  width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  color: inherit;
  text-align: left;
  font: inherit;
  cursor: pointer;
}
.dw-row-select:focus-visible {
  outline: 3px solid var(--md-duck-bill-orange);
  outline-offset: 2px;
  background: var(--md-ice-wash);
}
.dw-row-select span { display: block; color: var(--md-graphite); font-size: 12px; margin-top: 3px; }
.status { display: inline-flex !important; width: fit-content; padding: 5px 8px; border: 1.5px solid var(--md-charcoal-ink); border-radius: var(--radius-sm); font-size: 11px !important; font-weight: 700; text-transform: uppercase; letter-spacing: 0; color: var(--md-charcoal-ink) !important; font-family: var(--font-brand-mono); }
.status.included { background: var(--md-canary-banner); }
.status.borderline { background: var(--md-duck-bill-orange); }
.status.nearby { background: var(--md-sky-crayon); }
.dw-error { padding: 14px 18px; border: var(--border-ink); color: var(--md-charcoal-ink); background: #ffe0df; border-radius: var(--radius-sm); box-shadow: var(--shadow-hard); margin-bottom: 16px; display: flex; gap: 10px; align-items: center; }
.dw-error span { color: var(--md-charcoal-ink); }
.dw-empty { min-height: 220px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; color: var(--md-graphite); text-align: center; }
.dw-empty-duck { font-size: 44px; }
.dw-empty strong { color: var(--md-charcoal-ink); }
.dw-footer { display: grid; gap: 4px; text-align: center; color: var(--md-charcoal-ink); font-weight: 600; padding: 22px 18px 18px; }
.dw-footer span { display: block; }
@media (min-width: 768px) {
  .dw-shell { padding: 20px; }
  .duck-captain { width: 124px; top: 102px; right: 12px; }
  .duck-sparkle { width: 106px; left: 10px; }
  .duck-float { width: 132px; right: 10px; }
  .duck-sleepy { width: 112px; left: 24px; bottom: 28px; }
  .dw-hero h1 { font-size: 64px; }
  .duck-hero { width: 132px; }
  .dw-tagline { font-size: 21px; }
  .dw-kpi-grid { grid-template-columns: repeat(3, minmax(130px, 1fr)); }
  .dw-lake-panel { padding: 18px; }
  .dw-tech-grid { grid-template-columns: repeat(2, 1fr); }
  .dw-shelf-summary { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
@media (min-width: 1024px) {
  .dw-hero { padding: 24px; }
  .dw-hero h1 { font-size: 76px; }
  .duck-hero { width: 150px; margin-right: 10px; }
  .duck-lake-corner { width: 78px; right: 10px; top: 70px; }
  .dw-command-grid { grid-template-columns: minmax(0, 1.6fr) minmax(360px, .9fr); }
  .dw-command-grid .dw-control-top { grid-template-columns: 1fr; gap: 12px; }
  .dw-command-grid .dw-pill { min-height: 28px; padding: 4px 6px; font-size: 10px; }
  .dw-kpi-grid { grid-template-columns: repeat(6, minmax(120px, 1fr)); }
  .dw-worth-stack .dw-kpi-grid { grid-template-columns: repeat(3, minmax(120px, 1fr)); }
  .dw-worth-stack .dw-kpi { min-height: 64px; padding: 9px 10px; }
  .dw-worth-stack .dw-kpi-value { font-size: 22px; }
  .dw-worth-stack .dw-takeaway { padding: 8px 10px; }
  .dw-worth-stack .dw-takeaway-meta { gap: 3px 9px; }
  .dw-grid-main { grid-template-columns: minmax(420px, 1.1fr) minmax(360px, .9fr); }
  .dw-grid-side { grid-template-columns: minmax(260px, .75fr) minmax(360px, 1.25fr); }
  .dw-grid-side.detail-only { grid-template-columns: 1fr; }
}
@media (max-width: 767px) {
  .dw-hero, .dw-control-top { grid-template-columns: 1fr; display: grid; }
  .dw-hero { align-items: flex-start; padding-right: 88px; }
  .dw-duck-decor .dw-duck-figure { display: none; }
  .duck-hero { position: absolute; width: 82px; right: 4px; bottom: -20px; opacity: .5; }
  .duck-lake-corner { width: 56px; right: 4px; top: auto; bottom: 8px; opacity: .28; }
  .dw-story-rail { grid-template-columns: 1fr 1fr; }
  .dw-story-step { min-height: 64px; }
  .dw-threshold-copy { flex-direction: column; gap: 4px; }
  .dw-chip-row { flex-wrap: wrap; overflow-x: visible; }
  .dw-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
  .dw-kpi { min-height: 64px; padding: 9px 10px; }
  .dw-kpi-value { font-size: 23px; }
  .dw-takeaway-meta { gap: 4px 8px; }
  .dw-shelf-summary { grid-template-columns: 1fr 1fr; }
  .dw-decision-grid { grid-template-columns: 1fr; }
  .dw-table-wrap { border: 0; overflow: visible; }
  .dw-table { min-width: 0; border-collapse: separate; border-spacing: 0 8px; background: transparent; }
  .dw-table thead {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0 0 0 0);
  }
  .dw-table thead tr, .dw-table thead th {
    display: block;
    width: 1px;
    height: 1px;
    overflow: hidden;
    padding: 0;
    border: 0;
  }
  .dw-table tbody, .dw-table tr, .dw-table td { display: block; width: 100%; }
  .dw-table tbody { display: grid; gap: 8px; }
  .dw-table tr {
    padding: 10px;
    border: var(--border-ink);
    border-radius: var(--radius-sm);
    background: var(--md-frost-white);
  }
  .dw-table td {
    display: grid;
    grid-template-columns: 82px minmax(0, 1fr);
    gap: 8px;
    align-items: center;
    min-height: 28px;
    padding: 5px 0;
    border: 0;
    font-size: 13px;
  }
  .dw-table td::before {
    content: attr(data-label);
    color: var(--md-graphite);
    font-family: var(--font-brand-mono);
    font-size: 10px;
    font-weight: 800;
    text-transform: uppercase;
  }
  .dw-table td:first-child { grid-template-columns: 1fr; padding-top: 0; }
  .dw-table td:first-child::before { content: none; }
  .dw-bar-row { grid-template-columns: 1fr; }
}
`;
',
  api_version = 1
);
