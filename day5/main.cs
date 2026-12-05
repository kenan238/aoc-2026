using System.Collections.ObjectModel;
using System.Runtime.ConstrainedExecution;
using System.Runtime.InteropServices;

var rawButtons = File.ReadAllText("input.txt").Trim().Split(" ");
var buttons = new Button[rawButtons.Length];

foreach (var (index, button) in rawButtons.Index())
{
  var cleaned = button[1..(button.Length - 1)];
  buttons[index] = Button.Parse(cleaned);
}

HashSet<int> getDisplays(string initialDisplay, bool isPart1 = false)
{
  Queue<(string, int)> queue = new();
  Dictionary<(string, string), int> seen = new();
  HashSet<int> numSet = new();

  void once(string display, int depth = 0)
  {
    foreach (var button in buttons)
    {
      var newDisplay = button.Update(display);
      int newDepth = depth + 1;

      if (newDisplay.Length > 4)
        continue;

      int newCount = CollectionsMarshal.GetValueRefOrAddDefault(seen, (display, newDisplay), out _)++;
      if (newCount > 1)
        continue;

      int num = int.Parse(display);
      numSet.Add(num);

      if (isPart1 && depth >= 3)
        continue;
      
      queue.Enqueue((newDisplay, newDepth));
    }
  }

  queue.Enqueue((initialDisplay, 0));
  while (queue.Count > 0)
  {
    var (display, depth) = queue.Dequeue();
    once(display, depth);
  }

  return numSet;
}

HashSet<int> ints = getDisplays("0", isPart1: true);
Console.WriteLine("Part 1: " + ints.Sum());

ints = getDisplays("0");
Console.WriteLine("Part 2: " + ints.Sum());

abstract class Button
{
  public abstract string Update(string display);
  public static string Safely(string display)
  {
    string trimmed = display.TrimStart('0');
    return trimmed.Length == 0 ? "0" : trimmed;
  }
  public static Button Parse(string button)
  {
    if (button == "oct")
      return new OctalButton();
    else if (button == "bksp")
      return new BackspaceButton();

    switch (button[0])
    {
      case '*': return new MultiplyButton { Value = int.Parse(button[1..]) };
      case '/': return new DivideButton { Value = int.Parse(button[1..]) };
      default:
        if (button.Contains("->"))
        {
          var parts = button.Split("->");
          return new ReplaceButton { From = parts[0], To = parts[1] };
        }
        else
        {
          return new AppendButton { Value = button };
        }
    }

    throw new Exception($"Unknown button: {button}");
  }
}
class AppendButton : Button
{
  public required string Value { get; set; }
  public override string Update(string display) => Safely(display + Value);
}
class MultiplyButton : Button
{
  public required int Value { get; set; }
  public override string Update(string display)
  {
    try
    {
      return (int.Parse(display) * Value).ToString();
    }
    catch (OverflowException)
    {
      throw new Exception($"Overflow when multiplying {display} by {Value}");
    }
  }
}
class DivideButton : Button
{
  public required int Value { get; set; }
  public override string Update(string display) => (int.Parse(display) / Value).ToString();
}
class ReplaceButton : Button
{
  public required string From { get; set; }
  public required string To { get; set; }
  public override string Update(string display) => Safely(display.Replace(From, To));
}
class OctalButton : Button
{
  public override string Update(string display) => Convert.ToString(Convert.ToInt32(display), 8);
}
class BackspaceButton : Button
{
  public override string Update(string display) => Safely(display[..^1]);
}