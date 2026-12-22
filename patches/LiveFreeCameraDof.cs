// Compile alongside VLPostProcessPass in the embedded URP runtime.
namespace UnityEngine.Rendering.Universal
{
    public static class LiveFreeCameraDof
    {
        private static Camera current;
        private static int frame;

        public static void Begin(Camera camera)
        {
            current = camera;
            frame = Time.frameCount;
        }

        public static bool Skip(Camera camera)
        {
            return camera != null && current == camera && frame == Time.frameCount;
        }

        public static void End(Camera camera)
        {
            if (current == camera) current = null;
        }
    }
}
