const fs = require('fs');
const instructions = fs.readFileSync('input.txt', 'utf-8').split(/\r?\n/);
const parseRegex = /^(.+?)(?: if ([a-zA-Z]+) (<|>) (-{0,1}[0-9]+))?$/m;
const equationRegex = /([a-zA-Z]+) = ([a-zA-Z0-9\-]+) (\+|-) ([a-zA-Z0-9\-]+)/m;

// Splitting up direct operations and conditionals could've made this cleaner
// oh well

function clipInterval([lo, hi], op, anchor) 
{
  if (op === '<') hi = Math.min(hi, anchor - 1);
  if (op === '<=') hi = Math.min(hi, anchor);
  if (op === '>') lo = Math.max(lo, anchor + 1);
  if (op === '>=') lo = Math.max(lo, anchor);
  return lo <= hi ? [lo, hi] : null;
}

function mergeIntervals(intervals) 
{
  intervals.sort((a, b) => a[0] - b[0]);
  const merged = [intervals[0]];

  for (let i = 1; i < intervals.length; i++) 
  {
    const prev = merged[merged.length - 1];
    const curr = intervals[i];
    if (curr[0] <= prev[1] + 1)
      prev[1] = Math.max(prev[1], curr[1]);
    else
      merged.push(curr);
  }

  return merged;
}

const invertInterval = ([lo, hi], doSub, constant) => 
  doSub ? [constant - hi, constant - lo] : [lo - constant, hi - constant];

class Equation
{
  constructor (doSub, constant)
  {
    this.doSub = doSub;
    this.constant = constant;
    this.hasCondition = false;
    this.isLess = false;
    this.anchor = 0;
    this.seed = 2026;
  }

  setCondition(isLess, anchor)
  {
    this.hasCondition = true;
    this.isLess = isLess;
    this.anchor = anchor;
  }

  validatesCondition(number)
  {
    return ((this.isLess && number < this.anchor) || (!this.isLess && number > this.anchor));
  }

  perform()
  {
    const number = this.seed.perform ? this.seed.perform() : this.seed;

    if (this.hasCondition)
    {
      if (!this.validatesCondition(number))
        return number;
    }
    return this.doSub ? this.constant - number : number + this.constant;
  }

  solveSeed(intervals) 
  {
    return this.seed.solve ? this.seed.solve(intervals) : intervals;
  }

  solve(intervals)
  {
    // intervals because a normal backwards search would kill ram
    if (!this.hasCondition)
      return this.solveSeed(mergeIntervals(
        intervals.map(x => 
          invertInterval(x, this.doSub, this.constant))
        ));

    const next = [];
    for (const interval of intervals)
    {
      // so basically, to go in reverse, we have 2 cases:
      // - the initial value x DID get modified, so:
      // - - we undo the math first to get the original incoming interval
      // - - check if it is actually valid, since for x to have actually taken this path, it should've satisfied the cond
      // - the initial value x Did not get modified.. so:
      // - - clip off the ones that passed the condition

      const preTrue = invertInterval(interval, this.doSub, this.constant)
      const validTrue = clipInterval(preTrue, this.isLess ? '<' : '>', this.anchor);
      if (validTrue) 
        next.push(validTrue);

      const validFalse = clipInterval(interval, this.isLess ? '>=' : '<=', this.anchor);
      if (validFalse) 
        next.push(validFalse);
    }
    intervals = mergeIntervals(next);

    return this.solveSeed(intervals);
  }
}

let eq;
for (const instruction of instructions)
{
  const [_, line, checkedVariable, sign, anchor] = instruction.match(parseRegex);
  const [__, variable, operand, operation, operand2] = line.match(equationRegex);
  const doSub = operation === '-';

  const constant = +(doSub ? operand : operand2);
  const equation = new Equation(doSub, constant);

  if (checkedVariable)
    equation.setCondition(sign == '<', +anchor);

  if (!eq)
    eq = equation;
  else
  {
    equation.seed = eq;
    eq = equation;
  }
}

console.log('Part 1', eq.perform())

// Part 2
// We need a solver, so we go in inverse now
// Use intervals instead of processing every path (yeouchs)
// since with intervals, we can process all possible paths at the same time without
// recursing to hell and back..

const intervals = eq.solve([[2026, 2026]]);
let total = 0;
for (const [lo, hi] of intervals)
  total += hi - lo + 1;
console.log('Part 2', total);