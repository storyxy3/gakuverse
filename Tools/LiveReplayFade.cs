// LiveHost.Perform 的片尾淡黑判定，供播放器工程接入。
// 在已有的淡黑未启动分支中调用。blackTintStart 使用本轮播放的
// LIVE_BLACK_TINT 起点（演出时长减 0.8 秒），与 time 使用同一时间轴。
// 传入已有的结束回调，保留其暂停等副作用。不要再单独调用一次回调。
internal static class LiveReplayFade
{
    internal static bool ShouldStartFade(
        float time, float blackTintStart, float fallbackEnd,
        System.Func<float, bool> checkEnd)
    {
        if (checkEnd == null)
            return time >= fallbackEnd;

        // 重播后，上一轮的结束信号可能仍为 true。
        bool ended = checkEnd(time);
        return ended && time >= blackTintStart;
    }
}

#if LIVE_REPLAY_FADE_TEST
// 单独验证：csc /define:LIVE_REPLAY_FADE_TEST LiveReplayFade.cs
// 运行 LiveReplayFade.exe，断言失败时抛出异常。
internal static class LiveReplayFadeTest
{
    private static void Expect(bool condition, string name)
    {
        if (!condition)
            throw new System.Exception(name);
    }

    public static void Main()
    {
        const float tint = 32.28771f - 0.8f;
        const float end = 31.9f;
        int calls = 0;
        System.Func<float, bool> ended = t => { calls++; return true; };
        Expect(LiveReplayFade.ShouldStartFade(31.908904f, tint, end, ended), "first end");
        Expect(!LiveReplayFade.ShouldStartFade(0.0333357f, tint, end, ended), "replay");
        Expect(!LiveReplayFade.ShouldStartFade(17.069896f, tint, end, ended), "seek");
        Expect(LiveReplayFade.ShouldStartFade(tint, tint, end, ended), "tint boundary");
        Expect(!LiveReplayFade.ShouldStartFade(end, tint, end, t => false), "not ended");
        Expect(LiveReplayFade.ShouldStartFade(end, tint, end, ended), "second end");
        Expect(calls == 5, "callback count");
        Expect(!LiveReplayFade.ShouldStartFade(tint, tint, end, null), "early fallback");
        Expect(LiveReplayFade.ShouldStartFade(end, tint, end, null), "fallback end");
    }
}
#endif
