## Rock Paper Scissors Writeup

### Language

Python 3.11 - No third party libraries

### Build Instructions

No instructions - the program can be run from the root directory via

```
echo '{"opponent":"test","history":["rock","paper","rock"]}' | python -m rock_paper_scissors.play
```

assuming you have python 3.11 in your path.

### Approach and Design Choice

I first thought about this from a purely mathematical standpoint. The real stated goal is not to win, but rather to avoid losing, as ties count towards your success rate (of 70%). When thought of from that perspective, the only way to avoid losing a game of rock paper scissors is to be a purely random player. This is the simplest strategy that cannot be exploited by an opponent, even one that has a perfect memory and knows all of your past plays.

The obvious issue is that this basically locks you into a ~66% success rate. Now I needed to focus on moving some of those losses over into the win column. I began thinking about how humans play. Most try to be 'random' but end up favoring certain moves over others. I wanted my bot to learn from this and adjust. Therefore, after I had more than 3 plays of history from any given opponent, I began to build a distribution of their moves and just invert it to play whatever was most likely to beat their habits. This had a few benefits as a core strategy:

- It does no worse against random than random itself (still hard to exploit)
- It increases the win rate as the move distribution moves away from pure randomness, converging on 100% in the extreme case of 1 move (a player type that I mocked and beat almost every game)

But I was stll missing some edge. The next problem I noticed was that a player playing on a cycle that simply repeated but contained an even distribution of moves would cause my bot to play 'random' in the long term. Simple cycle detection, however, could move the success rate against such a bot from the baseline ~66% up to ~100%. I made a few judgement calls here: 

- I am only detecting pure cycles. While there are ways I could attempt to detect cycles with occasional blips, with only 10 moves it would be tough be too certain about this and I could open myself up to exploitation by an opponent that could try to bait me. 
- I am only attempting to detect cycles up to length 5 in this case. That is because anything more than this just isn't possible given the above.

The last player types I thought about were reactive players. There is a pure reactive player who just plays whatever would beat my last move. The other is a more complex markov function (still first order). I determined that it wasn't going to be possible to exploit these players in any meaningful way, and that it was safest to just revert to my base strategy which would prevent them from gaining and edge on me. Again, it would be hard to manipulate a markov player unless I knew what moves I had fed it and had a decent guess of what its initial state was. Therefore I chose to play those random as well. 

The biggest thing I actually had to sit and convince myself of was that I shouldn't use a markov function myself (perhaps second or third order). The reason I didn't was because I convinced myself that with 10 moves a markov function was going to add a ton of complexity for very little gain. I was already:

- Protected from exploitation
- Winning ~100% of the time against 'dumb' opponents
- Adjusting for biased opponents well enough.

In a real project, introducing a large amount of complexity for a small marginal gain in performance should be discouraged. 

### Assumptions

- The only real assumption I needed to make with regards to the spec was that sandboxed meant no access to the filesystem (only network was specified, this can be taken a number of ways). I also made the assumption that it was fair game for my opponent to have a better memory than me (access to all of my previous moves). Theoretically, I could have implemented more complicated models (like importing some kind of LASSO model from sciktlearn and attempting to build betas for a move matrix) - but again, I decided that due to my models fallback on random moves this kind of stress testing was unnecesarry for the exercise.

### Trade-Offs

As I have alluded to a few times, I made a complexity vs performance trade off a number of times. 

- No markov model - I wouldn't do any better against the unexploited strategies and I found it more complicated
- No LASSO (or similar regression) - I was tempted to explore some of this more given that you have 100 milliseconds per invocation. This is a long time, even for python, but I decided that the marginal returns weren't there. 
- Input could come in malformed. If the JSON couldn't be read at all, I play random. For individual line items, if one isn't a move I omit it from the memory. I assume in this case that a bad 'print' for an opponent is a forfeit was well and that I shouldn't be factoring those into my strategy.
- Direct cycle detection vs probabilistic. With such a small sample, I decided it was a better deal to just guarantee 100% victory against cycles of 1-5. Anything more was going to introduce a lot of complexity into the code with unclear ROI.

### Hero vs Hero Performance

I named my bot Hero because that is the name given to the player that you follow and want to win (most often thought of as yourself) when teaching game theory optimal poker. While this isn't quite as high stakes, the name still fits. Much like in poker, when the hero plays against someone with an identical strategy, you can see results that might not be obvious at first. In this experiment, the result is that the frequency of ties is reduced a fair bit from its expected value. Wins and losses were still evenly distributed. The following is a snipped following 100k matches (although the behavior is observed in as little as 100) 

```
Per Player: {0: Results(wins=38575, losses=38433, ties=22992)}
```

This was expected. The reason behind this is the fact that I only play truly random for 3 turns before attempting to compensate for drif in my opponent. This means there is only a 22% chance that the two heros go into the compensation phase playing random. Take the extreme case of:

- Hero A plays rock 3x
- Hero B plays paper 3x

Once compensation kicks in, Hero B is incentivized to continue playing paper. It will see it as an unbeatable strategy. Hero A, on the other hand, believes it must play scissors at all costs. This is most likely to continue for a few turns, until hero B realizes its being beaten up on, at which case it is most likely to switch to rock. The probabilities play out such that the two models often end up 'chasing' eachother and taking turns being very biased. The 10 move context limit allows this to go on, as they are always stuck compensating given a biased sample. 

### Conclusion

I actually had a lot of fun doing this. It was one of the more fun take home challenges I have been given, and if I didn't have such a busy work week running in parallel I would have likely spent more time experimenting with some more advnaced opponents. Hoping to hear from your team soon and learn a little more about what you are building. Cheers!