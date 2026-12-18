# Roadmap

How Bitcoin Buddy gets to its [north star](VISION.md#north-star): any careful bitcoiner can help a friend buy a little bitcoin, understand it, and make their own choices through a crash.

The bot and the first playbook are being built side by side. Everything after them builds on that first playbook, once it has worked with real helpers and their friends. Everything past "Now" is a plan.

## Now

- **The bot.** [bitcoin-buddy-core](https://github.com/bitcoinbuddyhq/bitcoin-buddy-core), for bitcoiners who sell bitcoin directly to friends and family over Signal. In early testing.
- **The playbook.** Being gathered from bitcoiners who already help people start well.

## Next: the playbook

The playbook has two parts, written in this order:

1. **For the helper.** How the bitcoiners who do this well have the first conversation, what they say about risk before any buy, how small a first buy should be, what they do in a crash, how they hold coins for a friend who is not ready for their own keys and hand them over when the friend is, and when they stop trying. A friend who wants to wait, or says no, is respected. It is for the bitcoiner who wants to help a friend but doesn't know how to start, or is afraid of being blamed when the price falls.
2. **For the friend.** Short material the helper hands over: what bitcoin is in plain words, the risks, how to start small, and who holds the keys. Each piece can be read in one sitting. It goes with a conversation and never replaces one.

## Later: a playbook for each place

Starting looks different in each country and community: the payment methods, the local rules, the language, and what people are afraid of. Once one playbook has worked with real friends, bitcoiners in other countries and communities adapt it. The principles of [honest selling](VISION.md#honest-selling) stay the same. The details become local. A local playbook points to local sources on rules and taxes. It is not legal or tax advice.

## Later: an agent for hard questions

An open-source AI agent that knows bitcoin and knows the playbook, for the moments when a friend is worried: a crash, a scary headline, a "bitcoin is dead" video.

- **Honest, not a debater.** Some fears are wrong, and some are real risks. The agent says which is which. The goal is a friend who understands, not a friend who has been talked out of a worry.
- **Careful with facts.** It gives its sources, and it says when it is not sure, for example about today's headline.
- **The helper sets the tone.** The helper, or whoever runs the community, sets how the agent answers. The helper can bring a friend's question and get a draft, which they check and send in their own words. A friend can also ask the agent directly, and always knows they are talking to a private AI agent, not a person.
- **Private.** A helper can run the agent with a local model on their own node, such as Start9 or Umbrel, or on a private server. Or they can connect to a hosted instance with a private model, run by someone they know. One hosted instance can serve many communities. Either way, a friend's questions go only to a model whose owner the helper knows.
- **It comes after the playbook,** because the playbook is what it knows.

## What does not change

Everything under [what we will not do](VISION.md#what-we-will-not-do) applies to each step: no promised returns, no hype, no company in the middle, no exchange.
