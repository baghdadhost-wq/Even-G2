using System;
using System.Collections.Generic;
using Antmicro.Renode.Peripherals;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.CPU;
namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    // Explicitly written DSI configuration subset. No panel or link emulation.
    public sealed class G2DsiConfig : IDoubleWordPeripheral, IKnownSize
    {
        public long Size => 0x8000;
        private readonly Dictionary<long,uint> values = new Dictionary<long,uint>();
        private void Reject(long offset)
        {
            Console.WriteLine("G2_GPU_REJECT offset={0:X}",offset);
            throw new CpuAbortException("unqualified DSI access");
        }
        public uint ReadDoubleWord(long offset)
        {
            uint v;
            if(values.TryGetValue(offset,out v)) return v;
            Reject(offset);return 0;
        }
        public void WriteDoubleWord(long offset,uint value)
        {
            if((offset==0x44 && value<=0xffff) || (offset==0x58 && value>=1 && value<=3) || (offset==0xA0 && value<=15))
                {values[offset]=value;return;}
            Reject(offset);
        }
        public void Reset(){values.Clear();}
    }
}
