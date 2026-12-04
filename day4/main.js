const fs = require('fs');
const lines = fs.readFileSync('input.txt', 'utf-8').split(/\r?\n/);

const slidingWindow = (window, instr) =>
{
  for (let i = 0; i < window.length; i++)
  {
    if (window[i] === '?')
      continue;
    if (instr[i] !== ' ' && instr[i] !== window[i])
      return false; // trying to overwite an existing instruction with a new one (cant fit)
    instr[i] = window[i];
  }

  return true;
}

const findSequence = (line) =>
{
  const known = [...new Set(line)]
    .reduce((acc, char) => acc + (char !== '?'), 0);

  if (known === 0)
    return ['?'];

  for (let i = known; i <= line.length; i++)
  {
    const instrs = new Array(i).fill(' ');
    let OK = true;
    for (let j = 0; j < line.length; j += i)
    {
      const window = line.slice(j, j + i);
      if (!(OK &= slidingWindow(window, instrs))) break;
    }
    if (OK)
      return instrs;
  }
}

let total = 0;
for (const line of lines)
{
  const instrs = findSequence(line);
  total += instrs.length;
}
console.log('Part 1', total)

// Part 2
let total2 = 0;
const barcode = lines.join('');
const seq = findSequence(barcode);
console.log('Part 2', seq.length);