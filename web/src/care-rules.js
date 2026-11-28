export function resolveFeeding(animal, foodId, previousFeeds = 0) {
  const count = Math.max(0, Number(previousFeeds) || 0);
  if (!animal || foodId !== animal.food) {
    return { correct: false, feeds: count, points: 0, firstTime: false };
  }
  const firstTime = count === 0;
  return {
    correct: true,
    feeds: count + 1,
    points: firstTime ? 10 : 3,
    firstTime,
  };
}
